import { Composition } from "remotion";
import { Film } from "./Film";

export const RemotionRoot: React.FC = () => (
  <Composition id="Interfaz-Feliz-2027" component={Film} durationInFrames={1710} fps={60} width={1080} height={1920} defaultProps={{ plates: "plates", audio: true, titles: true }} />
);
