/**
 * Note: When using the Node.JS APIs, the config file
 * doesn't apply. Instead, pass options directly to the APIs.
 *
 * All configuration options: https://remotion.dev/docs/config
 */

import { existsSync } from "node:fs";
import { Config } from "@remotion/cli/config";

Config.setRspack(true);
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
Config.setDefaultPremountInSeconds(2);

// In Claude cloud sessions Remotion can't download its browser, so use the preinstalled one.
const cloudHeadlessShell = "/opt/pw-browsers/chromium_headless_shell";
if (existsSync(cloudHeadlessShell)) {
  Config.setBrowserExecutable(cloudHeadlessShell);
}
