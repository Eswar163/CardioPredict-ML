function predictInBrowser(profile) {
  const { weights, intercept, zeroReplacements } = browserModel;
  const features = {};

  for (const [name, value] of Object.entries(profile)) {
    if (Object.hasOwn(weights, name)) {
      const number = Number(value);
      features[name] = number === 0 ? (zeroReplacements[name] ?? 0) : number;
    } else {
      features[`${name}_${value}`] = 1;
    }
  }

  let logOdds = intercept;
  for (const [name, weight] of Object.entries(weights)) {
    logOdds += weight * (features[name] ?? 0);
  }
  return { score: 1 / (1 + Math.exp(-logOdds)), label: Number(logOdds > 0) };
}
