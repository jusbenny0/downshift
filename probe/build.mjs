import {build} from 'esbuild'
const v = process.argv[2]
const stub = {name: 'macro', setup(b) {
  b.onResolve({filter: /(is|productionEnum)\.macro/}, () => ({path: 'macro', namespace: 'm'}))
  b.onLoad({filter: /.*/, namespace: 'm'}, () => ({contents: 'export const isPreact=false,isReactNative=false,isReactNativeWeb=false; export default x => x'}))
  b.onResolve({filter: /^downshift-src$/}, () => ({path: `${process.cwd()}/src-${v}/src/hooks/index.ts`}))
}}
await build({entryPoints: ['probe/app.jsx'], bundle: true, outfile: `probe/${v}.js`, plugins: [stub],
  loader: {'.js': 'jsx'}, define: {'process.env.NODE_ENV': '"development"'}})
