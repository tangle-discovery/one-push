// What the misses of validation/cycle/cutout.md would do to the seven-of-fourteen study in analysis/edge.   node analysis/cycle/cutout_edge.mjs
// Uses that study's own functions and its pinned cycle model; writes nothing.
import * as St from '../edge/study.mjs';
const { E, state, evaluate, base }=St, M=E.matchEngine({...E.P}), k={turbine_area:M.turbine_area,vit_soi:M.vit_soi};
const load=.25, a0=evaluate({load}), o={...base,pmaxRef:a0.s.summary.pmax};
const a=evaluate({load},o);
const go=(name,par)=>{const c={load,nCut:7,...(par?{par:{...k,...par}}:{})}; const s=state(c); s.par=undefined; let r; try{r=evaluate(c,o)}catch(e){console.log(name,e.message);return}
 const m=r.s.summary; console.log(name.padEnd(28),'acid firing',(100*(r.firing/a.firing-1)).toFixed(0)+'%','engine',(100*(r.acid*a.kW/r.kW/a.acid-1)).toFixed(0)+'%','fuel +'+(m.bsfc-a.bsfc).toFixed(1),'lam',m.lambda.toFixed(2),'power kept',(100*m.engine_kW/a.kW).toFixed(1)+'%',m.fuelLimited?'FUEL LIMIT':'','pscav',(m.pscav/1e5).toFixed(2),'Ttop +'+(r.Ttop-a.Ttop).toFixed(0),m.converged)};
go('as in the study'); for(const x of [.5,1,1.5]) go('motoring loss +'+x+' bar',{fmep_a:E.P.fmep_a+x*1e5*.5}); for(const m of [.8,.45,.35]) go('mixing x'+m,{mix_c:E.P.mix_c*m});
