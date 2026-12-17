import {Composition, registerRoot} from 'remotion';
import {Hook, HOOK_DUR} from './Hook';
import {Main, MAIN_DUR} from './Main';
const Root = () => (<>
  <Composition id="HookA" component={Hook} defaultProps={{variant: 'doom' as const}} durationInFrames={Math.round(HOOK_DUR * 30)} fps={30} width={1920} height={1080} />
  <Composition id="HookB" component={Hook} defaultProps={{variant: 'black' as const}} durationInFrames={Math.round(HOOK_DUR * 30)} fps={30} width={1920} height={1080} />
  <Composition id="Main" component={Main} durationInFrames={Math.round(MAIN_DUR * 30)} fps={30} width={1920} height={1080} />
</>);
registerRoot(Root);
