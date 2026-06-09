import React from "react";
import { Composition } from "remotion";
import { JensenIntro } from "./JensenIntro";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="JensenIntro"
      component={JensenIntro}
      durationInFrames={300}
      fps={30}
      width={1920}
      height={1080}
    />
  );
};
