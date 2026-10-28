import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

export const Captions: React.FC<{pages: any[]; brand: any}> = ({pages, brand}) => {
	const frame = useCurrentFrame();
	const {fps, height} = useVideoConfig();
	const t = frame / fps;
	const page = pages.find((p) => t >= p.start && t < p.end);
	if (!page) return null;
	const c = brand.captions;
	const pf = frame - Math.round(page.start * fps);
	const scale = interpolate(spring({frame: pf, fps, config: {damping: 14, stiffness: 220}}), [0, 1], [0.84, 1]);
	const opacity = interpolate(pf, [0, 4], [0, 1], {extrapolateRight: 'clamp'});
	const all = page.lines.flat();
	const active = all.filter((w: any) => w.start <= t).pop();
	return (
		<div
			style={{
				position: 'absolute', left: 50, right: 50, top: height * c.y, transform: `translateY(-50%) scale(${scale})`, opacity,
				display: 'flex', flexDirection: 'column', alignItems: 'center', gap: c.fontSize * 0.12,
				fontFamily: `"${brand.font.family}", sans-serif`, fontWeight: brand.font.weight, fontSize: c.fontSize, lineHeight: 1.15, textAlign: 'center',
			}}
		>
			{page.lines.map((line: any[], li: number) => (
				<div key={li} style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: c.fontSize * 0.36}}>
					{line.map((w: any) => {
						const on = active?.i === w.i;
						return (
							<span
								key={w.i}
								style={{
									color: on ? c.highlightTextColor : c.textColor,
									background: on ? c.highlightColor : 'transparent',
									borderRadius: c.fontSize * 0.18, padding: `0 ${c.fontSize * 0.14}px`, margin: `0 ${-c.fontSize * 0.14}px`,
									WebkitTextStroke: on ? undefined : `${c.strokeWidth}px ${c.strokeColor}`, paintOrder: 'stroke fill',
									textShadow: on ? undefined : '0 6px 18px rgba(0,0,0,0.45)',
									transform: on ? 'scale(1.06)' : undefined, display: 'inline-block',
								}}
							>
								{w.w}
							</span>
						);
					})}
				</div>
			))}
		</div>
	);
};
