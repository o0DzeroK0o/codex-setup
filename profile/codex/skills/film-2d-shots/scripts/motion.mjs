// Deterministic 2D motion primitives. Units and art direction belong to the film.
function finite(value, name) {
  if (!Number.isFinite(value)) throw new TypeError(`${name} must be finite`);
  return value;
}
function point(value, name) {
  finite(value.x, `${name}.x`); finite(value.y, `${name}.y`); return value;
}
export function smooth(u) {
  finite(u, 'u'); u = Math.max(0, Math.min(1, u)); return u*u*(3-2*u);
}
export function track(keys, time) {
  finite(time, 'time');
  if (!Array.isArray(keys) || !keys.length) throw new TypeError('Track needs keyframes');
  for (let i=0;i<keys.length;i++) {
    finite(keys[i].t,'key time'); finite(keys[i].value,'key value');
    if (i && keys[i].t<=keys[i-1].t) throw new RangeError('Key times must increase');
    if (keys[i].ease && !['linear','smooth','hold'].includes(keys[i].ease)) throw new TypeError('Unknown easing');
  }
  if(time<=keys[0].t)return keys[0].value;
  for(let i=1;i<keys.length;i++) {
    const a=keys[i-1],b=keys[i];
    if(time===b.t)return b.value;
    if(time<b.t) {
      let u=(time-a.t)/(b.t-a.t);
      if(a.ease==='hold')u=0;
      if(a.ease==='smooth')u=smooth(u);
      return a.value+(b.value-a.value)*u;
    }
  }
  return keys.at(-1).value;
}
export function socketWorld(local, {position, pivot={x:0,y:0}, scale=1, rotation=0}) {
  point(local,'local');point(position,'position');point(pivot,'pivot');
  finite(scale,'scale');finite(rotation,'rotation');
  if(scale===0)throw new RangeError('Scale cannot be zero');
  const x=(local.x-pivot.x)*scale,y=(local.y-pivot.y)*scale;
  const c=Math.cos(rotation),s=Math.sin(rotation);
  return {x:position.x+c*x-s*y,y:position.y+s*x+c*y};
}
export function worldToScreen(world, camera, viewport) {
  point(world,'world');point(camera,'camera');
  const zoom=camera.zoom??1,rotation=camera.rotation??0;
  finite(zoom,'zoom');finite(rotation,'rotation');
  finite(viewport.width,'width');finite(viewport.height,'height');
  if(zoom<=0 || viewport.width<=0 || viewport.height<=0)throw new RangeError('Camera zoom and viewport size must be positive');
  const x=world.x-camera.x,y=world.y-camera.y,c=Math.cos(rotation),s=Math.sin(rotation);
  return {x:viewport.width/2+zoom*(c*x+s*y), y:viewport.height/2+zoom*(-s*x+c*y)};
}
export function transfer(time, {start,end,from,to}) {
  finite(time,'time');finite(start,'start');finite(end,'end');
  if(end<=start)throw new RangeError('Transfer end must follow start');
  const a=point(from(time),'from'),b=point(to(time),'to');
  const u=smooth((time-start)/(end-start));
  return {x:a.x+(b.x-a.x)*u,y:a.y+(b.y-a.y)*u};
}
