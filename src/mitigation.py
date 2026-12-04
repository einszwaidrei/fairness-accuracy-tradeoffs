import numpy as np

def compute_sample_weights(y_train, A_train):
    sample_weights = np.ones(len(y_train), dtype=float)

    for group in np.unique(A_train):
        group_frequency = np.mean(A_train == group)

        for label in np.unique(y_train):
            mask = (A_train == group) & (y_train == label)
            joint_frequency = np.mean(mask)

            if joint_frequency == 0:
                continue

            label_frequency = np.mean(y_train == label)
            sample_weights[mask] = (
                group_frequency * label_frequency / joint_frequency
            )

    return sample_weights