/** Resolve paths beneath the CommonGround Edge Function URL to bundled asset keys. */
export function resolveCommonGroundAssetPath(pathname) {
  const functionRoot = "/commonground-app";
  const rootIndex = pathname.lastIndexOf(functionRoot);
  const isFunctionRoute = rootIndex >= 0 &&
    (rootIndex + functionRoot.length === pathname.length ||
     pathname[rootIndex + functionRoot.length] === "/");
  if (isFunctionRoute && rootIndex + functionRoot.length === pathname.length) {
    return { redirectTo: pathname + "/", assetPath: null };
  }
  let assetPath = isFunctionRoute
    ? (pathname.slice(rootIndex + functionRoot.length) || "/")
    : (pathname || "/");
  if (assetPath !== "/" && assetPath.endsWith("/")) assetPath += "index.html";
  if (assetPath === "/study-buddy") assetPath = "/study-buddy/index.html";
  if (assetPath === "/encyclopaedia") assetPath = "/encyclopaedia/index.html";
  return { redirectTo: null, assetPath };
}
