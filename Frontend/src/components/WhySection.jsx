import { useRef, useState } from "react";
import "./WhySection.css";

function EgyptianCivilizationSection() {
  const videoRef = useRef(null);
  const [isPlaying, setIsPlaying] = useState(false);

  const handlePlay = () => {
    videoRef.current.play();
    setIsPlaying(true);
  };

  const handlePause = () => {
    videoRef.current.pause();
    setIsPlaying(false);
  };

  return (
    <section className="egyptSection_wrapper">
      <div className="egyptSection_inner">

        <span className="egyptSection_subtitle">
          THE ANCIENT
        </span>

        <h2 className="egyptSection_title">
          Egyptian civilization
        </h2>

        <div className="egyptSection_textRow">
          <p className="egyptSection_text">
            The ancient Egyptian civilization, famous for its pyramids,
            pharaohs, mummies, and tombs, flourished for thousands of years.
            But what was its lasting impact?
          </p>

          <p className="egyptSection_text">
            Watch the video below to learn how ancient Egypt contributed
            to modern-day society with its many cultural developments,
            particularly in language & mathematics.
          </p>
        </div>

        <div className="egyptSection_videoBox">
      <video
  ref={videoRef}
  className="egyptSection_video"
  src="/video/tot.mp4"
  onPause={() => setIsPlaying(false)}
  autoPlay
  muted
  loop
/>

       
        </div>

      </div>
    </section>
  );
}

export default EgyptianCivilizationSection;