import pandas as pd
import sys
from pathlib import Path
import numpy as np
from sklearn.model_selection import StratifiedGroupKFold
from prepare_dataset import selected_features
#the next two lines for resolving the import error 
#they add the root directory to the system path so that the module can be imported
ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT_DIR))


df= pd.read_csv("ML_model/data/processed/prepared_dataset.csv")
#               =======================         the split  80/10/10    ==========
#features
X = df[selected_features]
#target
y = df["label"]
#groups is an input not a feature.it is used to ensure that all samples from the same group are either in the training set or the test set,but not in both sets
groups = df["group_domain"]

# the principe of cross validation is to split the dataset into k folds ,train the model on k-2 folds and then validate and test it on the remaining folds, 
#it is useful for evaluating the model's performance and generalization ability
#stratified tries to preserve the proportions of the classes (phishing and legitimate)
#Group keeps rows belonging to the same group together
#KFold divides the dataset into k folds
sgkf = StratifiedGroupKFold(
    #It tells the algorithm to divide the dataset into 10 folds
    #8 of them will be used for training and 1 for validation and the rest(1) for testing in each iteration
    n_splits=10,
    #Shuffling helps distribute the groups across folds without messing with group integrity(the items remains in the same groups but the order of the groups is shuffled)
    shuffle=True,
    #the same data and settings produce the same split.
    random_state=42
)
#divides the dataset into 10 folds(FOLDS contains 10 folds), ensuring that each fold has a similar distribution of classes and that all samples from the same group are kept together.
FOLDS = list(sgkf.split(X, y, groups))
#test_idx takes the first fold(we choose the [0][1] not [0][0] because the second "[0]"is the list of indices of the remaining folds and the "[1]" holds the indice of the fold)
test_idx = FOLDS[0][1]
val_idx = FOLDS[1][1]
#train_idx get the remaining folds
train_idx = np.concatenate([
    FOLDS[i][1] for i in range(2, 10)
])
#after the folds split we have only the index of the rows in the dataset, we need to use these indices to get the actual data from the original dataset
#.iloc selects rows using their integer positions
X_train = X.iloc[train_idx]
y_train = y.iloc[train_idx]

X_val = X.iloc[val_idx]
y_val = y.iloc[val_idx]

X_test = X.iloc[test_idx]
y_test = y.iloc[test_idx]

# ====== verify the split ======
#check the dataset sizes after the split
print("Dataset sizes:")
print("Train:", len(X_train))
print("Validation:", len(X_val))
print("Test:", len(X_test))
#check the class distribution in each split
print("Train:", y_train.value_counts(normalize=True))
print("Validation:", y_val.value_counts(normalize=True))
print("Test:", y_test.value_counts(normalize=True))
#check if each group is only in one split
#set because a set does not contain duplicates, so if a group appears in more than one in a split, it will be counted only once in the set
train_groups = set(groups.iloc[train_idx])
val_groups = set(groups.iloc[val_idx])
test_groups = set(groups.iloc[test_idx])
print("Train / Validation:", len(train_groups & val_groups))
print("Train / Test:", len(train_groups & test_groups))
print("Validation / Test:", len(val_groups & test_groups))
print("Feature data types:")
print(df[selected_features].dtypes)

#create datasets for training, validation, and testing and save them as CSV files in the specified directory
train_df=df.iloc[train_idx]
train_df.to_csv("ML_model/data/processed/sets/train.csv", index=False)
val_df=df.iloc[val_idx]                 
val_df.to_csv("ML_model/data/processed/sets/validation.csv", index=False)
test_df=df.iloc[test_idx]
test_df.to_csv("ML_model/data/processed/sets/test.csv", index=False)