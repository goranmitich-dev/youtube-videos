import { CaptionTest } from "./CaptionTest";
import { MyComposition } from "./Composition";
import { VasaCompositions } from "./vasa/VasaVideo";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <MyComposition />
      <CaptionTest />
      <VasaCompositions />
    </>
  );
};
