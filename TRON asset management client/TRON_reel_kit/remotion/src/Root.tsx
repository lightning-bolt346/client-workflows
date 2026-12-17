import {Composition, registerRoot} from 'remotion';
import {Main, DUR} from './Main';
import {V2, DUR2} from './V2';
const Root = () => (<>
  <Composition id="Main" component={Main} durationInFrames={Math.round(DUR * 30)} fps={30} width={1080} height={1920} />
  <Composition id="V2" component={V2} durationInFrames={Math.round(DUR2 * 30)} fps={30} width={1080} height={1920} />
</>);
registerRoot(Root);
