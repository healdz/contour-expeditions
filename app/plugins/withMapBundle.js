// Ships our own topo map (assets/map/ContourMap.bundle, made by tools/map-builder) inside the iPhone app,
// so the map works offline from the first launch and nothing is hosted on the website.
// On prebuild the folder is copied into the iOS project and added to the app's resources.
const fs = require("fs");
const path = require("path");
const { IOSConfig, withDangerousMod, withXcodeProject } = require("expo/config-plugins");

const NAME = "ContourMap.bundle";

module.exports = function withMapBundle(config) {
  config = withDangerousMod(config, [
    "ios",
    (cfg) => {
      const src = path.join(cfg.modRequest.projectRoot, "assets", "map", NAME);
      const dest = path.join(cfg.modRequest.platformProjectRoot, cfg.modRequest.projectName, NAME);
      fs.rmSync(dest, { recursive: true, force: true });
      fs.cpSync(src, dest, { recursive: true });
      return cfg;
    },
  ]);
  return withXcodeProject(config, (cfg) => {
    const name = cfg.modRequest.projectName;
    const filepath = `${name}/${NAME}`;
    if (!cfg.modResults.hasFile(filepath)) {
      IOSConfig.XcodeUtils.addResourceFileToGroup({ filepath, groupName: name, isBuildFile: true, project: cfg.modResults });
    }
    return cfg;
  });
};
