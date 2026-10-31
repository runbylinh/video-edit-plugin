import {Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, FONT} from './theme';

const useIn = (delay = 0) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	return spring({frame: frame - delay * fps, fps, config: {damping: 13, stiffness: 190}});
};
const useOut = (dur: number) => {
	const frame = useCurrentFrame();
	return interpolate(frame, [dur - 6, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
};

export const Chip: React.FC<{text: string; dur: number}> = ({text, dur}) => {
	const p = useIn();
	return (
		<div style={{position: 'absolute', top: 120, left: 0, right: 0, display: 'flex', justifyContent: 'center', opacity: useOut(dur) * Math.min(1, p * 2), transform: `translateY(${interpolate(p, [0, 1], [-40, 0])}px) scale(${interpolate(p, [0, 1], [0.8, 1])})`}}>
			<div style={{background: C.pink, color: '#fff', fontFamily: FONT, fontWeight: 900, fontSize: 56, padding: '18px 46px', borderRadius: 70, boxShadow: '0 14px 40px rgba(44,48,95,0.45)', letterSpacing: 1}}>{text}</div>
		</div>
	);
};

// Khối chữ nổi (hook mở đầu, câu chốt): thẻ trắng, chữ navy, từ nhấn khối hồng chữ trắng
export const TitleCard: React.FC<{lines: {t: string; hi?: boolean; s?: number}[][]; dur: number; top: number; size?: number; pop?: boolean}> = ({lines, dur, top, size = 62, pop}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const pp = spring({frame, fps, config: {damping: 8, stiffness: 210}});
	const p = useIn();
	return (
		<div style={{position: 'absolute', top, left: 40, right: 40, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6, opacity: useOut(dur) * Math.min(1, (pop ? pp : p) * 3), transform: pop ? `scale(${interpolate(pp, [0, 1], [0.3, 1])})` : `translateY(${interpolate(p, [0, 1], [-50, 0])}px)`, transformOrigin: 'center'}}>
			{lines.map((ln, i) => (
				<div key={i} style={{fontFamily: FONT, fontWeight: 900, fontSize: size * ((ln[0] as any).s ?? 1), color: '#fff', lineHeight: 1.22, display: 'flex', gap: 16, flexWrap: 'wrap', justifyContent: 'center', WebkitTextStroke: `${Math.round(size * 0.13)}px ${C.navy}`, paintOrder: 'stroke fill', textShadow: '0 6px 22px rgba(0,0,0,0.5)'}}>
					{ln.map((w, k) => (
						<span key={k} style={w.hi ? {background: C.pink, color: '#fff', borderRadius: 14, padding: '0 14px', WebkitTextStroke: '0px', textShadow: 'none'} : undefined}>{w.t}</span>
					))}
				</div>
			))}
		</div>
	);
};

export const LogoTab: React.FC<{width?: number}> = ({width = 120}) => (
	<div style={{position: 'absolute', top: 0, left: '50%', transform: 'translateX(-50%)', background: '#fff', borderRadius: '0 0 44px 44px', padding: '22px 52px 26px', boxShadow: '0 10px 30px rgba(44,48,95,0.25)'}}>
		<Img src={staticFile('brand/rbl-bieu-tuong-gradient.png')} style={{height: width, display: 'block'}} />
	</div>
);

export const EndCard: React.FC<{dur: number}> = ({dur}) => {
	const p = useIn();
	const frame = useCurrentFrame();
	return (
		<div style={{position: 'absolute', inset: 0, background: '#000', opacity: interpolate(frame, [0, 6], [0, 1], {extrapolateRight: 'clamp'})}}>
			<div style={{position: 'absolute', left: '50%', top: '50%', transform: `translate(-50%, -50%) scale(${interpolate(p, [0, 1], [0.85, 1])})`}}>
				<Img src={staticFile('brand/rbl-day-du-trang.png')} style={{width: 700, display: 'block'}} />
			</div>
		</div>
	);
};
