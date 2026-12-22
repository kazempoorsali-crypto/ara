# Machine learning and clustering in a thesis chapter

The failure mode here is not statistical, it is procedural: a model tuned on the test set
looks excellent and means nothing. Split discipline is the whole credibility of the section.

## Non-negotiable protocol

Declare the split before tuning and report it: train/validation/test proportions, the random
seed, and whether stratification was used. Fit scalers and encoders on the training fold only
and transform the others — fitting a scaler on the full dataset leaks test information and
inflates every metric that follows.

Report the metric on the held-out test set, not on training data and not the best validation
score. Cross-validated mean with standard deviation is the honest summary; a single lucky
split is not.

Always include a simple baseline. An ANN with R² 0.81 is only impressive next to an OLS that
reached 0.79 — and if OLS reached 0.79, the thesis should say the neural network added two
percentage points at a large cost in interpretability. That sentence is a finding.

Check for leakage explicitly: duplicated rows across splits, an identifier column used as a
feature, a target-derived feature, or time-ordered data split randomly. For any series with a
time index, split chronologically; random splitting of time-ordered data is a defect that
invalidates the results.

## ANN / MLP

```python
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import GridSearchCV, KFold
pipe = make_pipeline(StandardScaler(), MLPRegressor(max_iter=2000, random_state=42))
grid = {"mlpregressor__hidden_layer_sizes": [(8,), (16,), (16, 8)],
        "mlpregressor__alpha": [1e-4, 1e-3, 1e-2]}
gs = GridSearchCV(pipe, grid, cv=KFold(5, shuffle=True, random_state=42),
                  scoring="r2").fit(X_tr, y_tr)
```

Report the architecture actually used (layers, neurons, activation, solver, learning rate,
epochs, early-stopping criterion), the grid searched, the selected configuration and why, and
then train/validation/test metrics side by side. The gap between training and test metrics is
the overfitting evidence — show it rather than reporting only the favourable number.

For classification report accuracy, precision, recall, F1 and AUC with the confusion matrix.
Accuracy alone on imbalanced data is misleading: 94% accuracy when 94% of cases are the
majority class is a model that learned nothing, and the chapter must say so.

Interpretability: permutation importance is defensible and easy (`sklearn.inspection.
permutation_importance`). Connection-weight or Garson methods appear in older theses; if the
methodology names one, implement it and report it, but add permutation importance alongside.

## SVM / SVR

Scaling is mandatory, not optional — SVM on unscaled features silently produces poor results.
Tune C, γ and the kernel on validation data only, and report the grid. Compare at least a
linear and an RBF kernel; if linear performs comparably, prefer it and say why.

## Tree ensembles

Random forest and gradient boosting need no scaling. Report n_estimators, max_depth,
min_samples_leaf, and the OOB error for random forest. Use permutation importance rather than
the built-in impurity importance, which is biased toward high-cardinality features. If SHAP is
requested, report both the global summary and at least one local explanation.

## Clustering

State the distance metric, the scaling, and the outlier treatment before any k is chosen.
Determine k from evidence and show it: the elbow curve on inertia, the silhouette score across
candidate k values, and the Davies-Bouldin or Calinski-Harabasz index. Report the table of
indices across k, then justify the k adopted. Choosing k because the theory expects four
groups is legitimate only if stated as a theoretical constraint rather than presented as a
data-driven result.

```python
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, davies_bouldin_score
for k in range(2, 9):
    lab = KMeans(n_clusters=k, n_init=20, random_state=42).fit_predict(Xs)
    print(k, silhouette_score(Xs, lab), davies_bouldin_score(Xs, lab))
```

Then profile the clusters — this is what the chapter is actually for. A table of cluster means
per variable with a one-way ANOVA or Kruskal-Wallis per variable showing which variables
differentiate the clusters, cluster sizes, and a substantive name for each cluster grounded in
its profile. Report stability: re-run with different seeds and, if the assignments move
materially, report that the solution is unstable.

Hierarchical clustering: state the linkage method and report the dendrogram as a numbered
figure with the cut level marked.

## What belongs in the Word chapter versus the code file

The chapter carries the protocol, the hyperparameter table, the metrics table, the baseline
comparison, the importance table, and the figures. The code file carries the full pipeline
with the seed set, so that re-running it reproduces the reported numbers exactly. If the model
is stochastic and the seed was not fixed, the numbers are not reproducible and the chapter
must acknowledge that.
