import {Composition} from 'remotion';
import {Main} from './Main';
import {Style2} from './Style2';
import './fonts';

const empty: any = {baseDur: 1, tail: 2, pages: [], screens: [], frames: [], chips: [], texts: [], brand: {}};

export const Root: React.FC = () => (
	<>
	<Composition
		id="Main"
		component={Main}
		defaultProps={empty}
		fps={30}
		width={1080}
		height={1920}
		durationInFrames={30}
		calculateMetadata={({props}: any) => ({durationInFrames: Math.max(1, Math.round((props.baseDur + props.tail) * 30))})}
	/>
	<Composition id="Style2" component={Style2} defaultProps={empty} fps={30} width={1080} height={1920} durationInFrames={30}
		calculateMetadata={({props}: any) => ({durationInFrames: Math.max(1, Math.round((props.baseDur + props.tail) * 30))})} />
	</>
);
