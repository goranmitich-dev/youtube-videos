import { CaptionTest } from "./CaptionTest";
import { MyComposition } from "./Composition";
import { VasaCompositions } from "./vasa/VasaVideo";
import { ThumbnailCompositions } from "./vasa/Thumbnails";
import { GimliCompositions } from "./gimli/GimliVideo";
import { GimliThumbnailCompositions } from "./gimli/Thumbnails";
import { GridCompositions } from "./grid/GridVideo";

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
    </>
  );
};
