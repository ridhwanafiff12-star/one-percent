import { AbsoluteFill, Composition, interpolate, registerRoot, useCurrentFrame } from 'remotion';

const Hello = () => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 30], [0, 1], { extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill style={{ background: '#fff', alignItems: 'center', justifyContent: 'center' }}>
      <h1 style={{ opacity, fontFamily: 'sans-serif', fontSize: 160 }}>Kaizen</h1>
    </AbsoluteFill>
  );
};

registerRoot(() => (
  <Composition id="Hello" component={Hello} durationInFrames={90} fps={30} width={1080} height={1920} />
));
