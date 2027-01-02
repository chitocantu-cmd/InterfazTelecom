/**
 * Configuración de Remotion para el comercial SM58-LC.
 * Opciones: https://remotion.dev/docs/config
 */
import { Config } from "@remotion/cli/config";

Config.setRspack(true);
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(95);
Config.setOverwriteOutput(true);
Config.setDefaultPremountInSeconds(1);
// BT.709 de rango limitado: lo que esperan Instagram y Facebook (evita negros lavados o aplastados)
Config.setColorSpace("bt709");
