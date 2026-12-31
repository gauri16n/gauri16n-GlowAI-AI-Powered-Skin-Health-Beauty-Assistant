"""Train an EfficientNetB0 skin-condition classifier."""

import argparse
import json
import os
from pathlib import Path

os.environ.setdefault("TF_NUM_INTRAOP_THREADS", "2")
os.environ.setdefault("TF_NUM_INTEROP_THREADS", "1")

import tensorflow as tf

tf.config.threading.set_intra_op_parallelism_threads(2)
tf.config.threading.set_inter_op_parallelism_threads(1)


DEFAULT_DATASET = (
    Path(__file__).resolve().parents[2]
    / "DATASET-20251202T142134Z-1-001"
    / "DATASET"
)


def count_images(dataset_dir: Path, class_names: list[str]) -> dict[int, int]:
    counts = {}
    image_extensions = {".jpg", ".jpeg", ".png"}
    for class_index, class_name in enumerate(class_names):
        class_dir = dataset_dir / class_name
        counts[class_index] = sum(
            1
            for path in class_dir.rglob("*")
            if path.is_file() and path.suffix.lower() in image_extensions
        )
    return counts


def build_model(num_classes: int) -> tuple[tf.keras.Model, tf.keras.Model]:
    base_model = tf.keras.applications.EfficientNetB0(
        include_top=False,
        weights="imagenet",
        input_shape=(224, 224, 3),
    )
    base_model.trainable = False

    inputs = tf.keras.Input(shape=(224, 224, 3))
    x = tf.keras.layers.RandomFlip("horizontal")(inputs)
    x = tf.keras.layers.RandomRotation(0.08)(x)
    x = tf.keras.layers.RandomZoom(0.10)(x)
    x = tf.keras.layers.Lambda(
        tf.keras.applications.efficientnet.preprocess_input,
        name="preprocess",
    )(x)
    x = base_model(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dropout(0.25)(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax")(x)

    model = tf.keras.Model(inputs, outputs)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model, base_model


def train(
    dataset_dir: Path,
    output_dir: Path,
    epochs: int,
    batch_size: int,
    resume: bool = False,
) -> None:
    if not dataset_dir.is_dir():
        raise FileNotFoundError(f"Dataset directory not found: {dataset_dir}")
    if epochs < 2:
        raise ValueError("epochs must be at least 2 to include fine-tuning")

    train_ds = tf.keras.utils.image_dataset_from_directory(
        dataset_dir,
        labels="inferred",
        label_mode="int",
        image_size=(224, 224),
        batch_size=batch_size,
        validation_split=0.2,
        subset="training",
        seed=42,
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        dataset_dir,
        labels="inferred",
        label_mode="int",
        image_size=(224, 224),
        batch_size=batch_size,
        validation_split=0.2,
        subset="validation",
        seed=42,
    )

    class_names = train_ds.class_names
    class_counts = count_images(dataset_dir, class_names)
    total_images = sum(class_counts.values())
    class_weights = {
        class_index: total_images / (len(class_names) * count)
        for class_index, count in class_counts.items()
        if count > 0
    }

    train_ds = train_ds.cache().shuffle(1000).prefetch(tf.data.AUTOTUNE)
    val_ds = val_ds.cache().prefetch(tf.data.AUTOTUNE)

    model, base_model = build_model(len(class_names))
    output_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_path = output_dir / "best_skin_condition.weights.h5"
    if resume and checkpoint_path.is_file():
        model.load_weights(checkpoint_path)
        print(f"Resuming from saved best weights: {checkpoint_path}")

    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            checkpoint_path,
            monitor="val_accuracy",
            save_best_only=True,
            save_weights_only=True,
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.2,
            patience=3,
            min_lr=1e-6,
        ),
    ]

    warmup_epochs = max(1, epochs * 4 // 5)
    print(f"Training for exactly {epochs} epochs ({warmup_epochs} frozen + "
          f"{epochs - warmup_epochs} fine-tuning).")
    model.fit(
        train_ds,
        validation_data=val_ds,
        initial_epoch=0,
        epochs=warmup_epochs,
        class_weight=class_weights,
        callbacks=callbacks,
        shuffle=False,
    )

    model.load_weights(output_dir / "best_skin_condition.weights.h5")
    base_model.trainable = True
    for layer in base_model.layers[:-20]:
        layer.trainable = False
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.fit(
        train_ds,
        validation_data=val_ds,
        initial_epoch=warmup_epochs,
        epochs=epochs,
        class_weight=class_weights,
        callbacks=callbacks,
        shuffle=False,
    )

    val_loss, val_accuracy = model.evaluate(val_ds, verbose=1)
    model.save(output_dir / "glowai_efficientnetb0.keras")
    (output_dir / "labels.json").write_text(
        json.dumps(class_names, indent=2),
        encoding="utf-8",
    )
    print(f"Final validation loss: {val_loss:.4f}")
    print(f"Final validation accuracy: {val_accuracy:.4%}")
    print(f"Saved model and labels to {output_dir}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset-dir", type=Path, default=DEFAULT_DATASET)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parents[2] / "models",
    )
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Initialize training from the saved best checkpoint if it exists.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    train(args.dataset_dir, args.output_dir, args.epochs, args.batch_size, args.resume)
