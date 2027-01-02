import { CaptionTest } from "./CaptionTest";
import { MyComposition } from "./Composition";
import { VasaCompositions } from "./vasa/VasaVideo";
import { ThumbnailCompositions } from "./vasa/Thumbnails";
import { GimliCompositions } from "./gimli/GimliVideo";
import { GimliThumbnailCompositions } from "./gimli/Thumbnails";
import { GridCompositions } from "./grid/GridVideo";
import { GridThumbnailCompositions } from "./grid/Thumbnails";
import { HyattCompositions } from "./hyatt/HyattVideo";
import { HyattThumbnailCompositions } from "./hyatt/Thumbnails";
import { OrbitCompositions } from "./orbit/OrbitVideo";
import { OrbitThumbnailCompositions } from "./orbit/Thumbnails";
import { AiThumbnailCompositions } from "./aiteam/Thumbnails";
import { AiShortCompositions } from "./aiteam/Shorts";
import { AiTeamCompositions } from "./aiteam/AiTeamVideo";
import { AiPreviews } from "./aiteam/three/Preview";
import { SocialCompositions } from "./social/VerticalClip";
import { OrbitPreviews } from "./orbit/three/OrbitView";
import { AtriumPreviews, DiagramPreviews } from "./hyatt/three/Preview";
import { Ariane5Compositions } from "./ariane5/Ariane5Video";
import { A5Previews } from "./ariane5/three/Preview";
import { A5ShortCompositions } from "./ariane5/Shorts";
import { SurfPreviews } from "./surfside/three/Preview";
import { MolassesPreviews } from "./molasses/three/Preview";
import { MolPreviews } from "./molasses-alt/three/Preview";
import { Shot2OptionCompositions } from "./surfside/shots/Shot2Options";
import { SurfShortCompositions } from "./surfside/Shorts";
import { MolShortCompositions } from "./molasses-alt/Shorts";
import { KbShortCompositions } from "./keybridge/Shorts";
import { MtShortCompositions } from "./millennium/Shorts";
import { RaceShortCompositions } from "./airace/Shorts";
import { SurfsideCompositions } from "./surfside/SurfsideVideo";
import { MolassesCompositions } from "./molasses/MolassesVideo";
import { MolassesCompositions as MolassesAltCompositions } from "./molasses-alt/MolassesVideo";
import { SoyuzCompositions } from "./soyuz11/SoyuzVideo";
import { SoyShortCompositions } from "./soyuz11/Shorts";
import { SoyuzPreviews } from "./soyuz11/three/scenes";
import { KeyBridgeCompositions } from "./keybridge/KeyBridgeVideo";
import { MillenniumCompositions } from "./millennium/MillenniumVideo";
import { AiRaceCompositions } from "./airace/AiRaceVideo";
import { RacePreviews } from "./airace/three/Preview";
import { KbKitPreview, KbPreviews } from "./keybridge/three/Preview";
import { MtKitPreviews } from "./millennium/shots/KitPreview";
import { MtPreviews } from "./millennium/three/Preview";
import { Max737Compositions } from "./max737/Max737Video";
import { MaxShortCompositions } from "./max737/Shorts";
import { MaxRemakeCompositions } from "./max737/Remake";
import { TitanCompositions } from "./titan/TitanVideo";
import { TitanShortCompositions } from "./titan/Shorts";
import { TitanRemakeCompositions } from "./titan/Remake";
import { SolarRemakeCompositions } from "./solarstorm/Remake";
import { SolarStormCompositions } from "./solarstorm/SolarStormVideo";
import { SolarStormShortCompositions } from "./solarstorm/Shorts";
import { SolarPreviews } from "./solarstorm/three/Preview";
import { SolarKitPreviews } from "./solarstorm/shots/KitPreview";
import { GpsDownCompositions } from "./gpsdown/GpsDownVideo";
import { GpsRemakeCompositions } from "./gpsdown/Remake";
import { GpsDownShortCompositions } from "./gpsdown/Shorts";
import { GpsKitPreviews } from "./gpsdown/shots/KitPreview";
import { GpsPortPreviews } from "./gpsdown/three/PortPreview";
import { PilotCompositions } from "./pilot/TitanPilot";
import { NewGlennPrevisCompositions } from "./newglenn/Previs";
import { NewGlennVideoComposition } from "./newglenn/Video";
import { NewGlennShortCompositions } from "./newglenn/Shorts";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <MyComposition />
      <CaptionTest />
      <VasaCompositions />
      <ThumbnailCompositions />
      <GimliCompositions />
      <GimliThumbnailCompositions />
      <GridCompositions />
      <GridThumbnailCompositions />
      <HyattCompositions />
      <HyattThumbnailCompositions />
      <OrbitCompositions />
      <OrbitThumbnailCompositions />
      <SocialCompositions />
      <AiThumbnailCompositions />
      <AiShortCompositions />
      <AiTeamCompositions />
      <AiPreviews />
      <OrbitPreviews />
      <AtriumPreviews />
      <DiagramPreviews />
      <Ariane5Compositions />
      <A5ShortCompositions />
      <A5Previews />
      <SurfsideCompositions />
      <MolassesCompositions />
      <SoyuzCompositions />
      <SoyShortCompositions />
      <SoyuzPreviews />
      <KeyBridgeCompositions />
      <MillenniumCompositions />
      <MtShortCompositions />
      <MaxRemakeCompositions />
      <Max737Compositions />
      <MaxShortCompositions />
      <TitanCompositions />
      <TitanShortCompositions />
      <TitanRemakeCompositions />
      <SolarRemakeCompositions />
      <SolarStormCompositions />
      <SolarStormShortCompositions />
      <SolarPreviews />
      <SolarKitPreviews />
      <GpsRemakeCompositions />
      <GpsDownCompositions />
      <GpsDownShortCompositions />
      <GpsKitPreviews />
      <GpsPortPreviews />
      <AiRaceCompositions />
      <RacePreviews />
      <KbPreviews />
      <KbKitPreview />
      <MtKitPreviews />
      <MtPreviews />
      <SurfPreviews />
      <MolassesPreviews />
      <MolassesAltCompositions />
      <MolPreviews />
      <Shot2OptionCompositions />
      <SurfShortCompositions />
      <MolShortCompositions />
      <KbShortCompositions />
      <RaceShortCompositions />
      <PilotCompositions />
      <NewGlennPrevisCompositions />
      <NewGlennVideoComposition />
      <NewGlennShortCompositions />
    </>
  );
};
