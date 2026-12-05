// Gradient boosting forecast in the browser: init + learning_rate * sum of tree outputs.
// Same rule as scikit-learn: go left when x[feature] <= threshold. Verified against sklearn by tests/js/check_model.mjs.
export function predict(model, row) {
  let total = model.init;
  for (const t of model.trees) {
    let node = 0;
    while (t.left[node] !== -1) {
      const x = row[model.features[t.feature[node]]];
      node = x <= t.threshold[node] ? t.left[node] : t.right[node];
    }
    total += model.learning_rate * t.value[node];
  }
  return total;
}
