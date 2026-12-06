import { CaptionTest } from "./CaptionTest";
import { MyComposition } from "./Composition";
import { VasaCompositions } from "./vasa/VasaVideo";
import { ThumbnailCompositions } from "./vasa/Thumbnails";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <MyComposition />
      <CaptionTest />
      <VasaCompositions />
      <ThumbnailCompositions />
    </>
  );
};
