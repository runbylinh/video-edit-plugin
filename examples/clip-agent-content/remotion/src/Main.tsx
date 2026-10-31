import {AbsoluteFill, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {Captions} from './Captions';
import {ScreenCard} from './Card';
import {FrameView} from './Frames';
import {Chip, EndCard, TitleCard} from './Overlays';
import {useBrandFont} from './fonts';

const FPS = 30;
const ease = (x: number) => Math.min(1, Math.max(0, x));

export const Main: React.FC<any> = (p) => {
	const frame = useCurrentFrame();
	const t = frame / FPS;
	useBrandFont(p.brand.font?.family, null);
	// Khi có thẻ màn hình: đẩy mặt người lên một chút để không bị che miệng
	let f = 0;
	for (const s of [...p.screens, ...(p.shifts ?? [])]) f = Math.max(f, ease((t - s.start) / 0.35) * ease((s.end - t) / 0.3));
	const sc = 1 + 0.1 * f;
	const ty = -130 * f;
	return (
		<AbsoluteFill style={{background: '#000'}}>
			<Sequence from={0} durationInFrames={Math.round(p.baseDur * FPS)}>
				<AbsoluteFill style={{transform: `translateY(${ty}px) scale(${sc})`, transformOrigin: 'top center'}}>
					<OffthreadVideo src={staticFile('base.mp4')} style={{width: '100%', height: '100%', objectFit: 'cover', filter: 'brightness(1.14) contrast(1.03) saturate(1.05)'}} />
				</AbsoluteFill>
			</Sequence>
			{p.screens.map((s: any) => (
				<Sequence key={s.id} from={Math.round(s.start * FPS)} durationInFrames={Math.round((s.end - s.start) * FPS)}>
					<ScreenCard item={s} />
				</Sequence>
			))}
			{p.frames.map((fr: any) => (
				<Sequence key={fr.id} from={Math.round(fr.start * FPS)} durationInFrames={Math.round((fr.end - fr.start) * FPS)}>
					<FrameView item={fr} />
				</Sequence>
			))}
			{(p.topScreens ?? []).map((s: any) => (
				<Sequence key={'top' + s.id} from={Math.round(s.start * FPS)} durationInFrames={Math.round((s.end - s.start) * FPS)}>
					<ScreenCard item={s} />
				</Sequence>
			))}
			{p.chips.map((c: any, i: number) => (
				<Sequence key={i} from={Math.round(c.start * FPS)} durationInFrames={Math.round((c.end - c.start) * FPS)}>
					<Chip text={c.text} dur={Math.round((c.end - c.start) * FPS)} />
				</Sequence>
			))}
			{p.texts.map((c: any, i: number) => (
				<Sequence key={'t' + i} from={Math.round(c.start * FPS)} durationInFrames={Math.round((c.end - c.start) * FPS)}>
					<TitleCard lines={c.lines} size={c.size} pop={c.pop} top={c.top} dur={Math.round((c.end - c.start) * FPS)} />
				</Sequence>
			))}
			<Captions pages={p.pages} brand={p.brand} />
			{p.tail > 0 && (
				<Sequence from={Math.round(p.baseDur * FPS)} durationInFrames={Math.round(p.tail * FPS)}>
					<EndCard dur={Math.round(p.tail * FPS)} />
				</Sequence>
			)}
		</AbsoluteFill>
	);
};
