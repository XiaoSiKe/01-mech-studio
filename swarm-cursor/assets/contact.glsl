// Screen-space crease and contact shading in a finite world-space radius.
uniform sampler2D depths;
uniform vec2 resolution;
uniform float scaleY;
uniform float aspect;
float depth(vec2 p){
  float z=texture2D(depths,p).r;
  return .15*150./(150.-z*149.85);
}
void main(){
  vec2 uv=gl_FragCoord.xy/resolution;
  float z=depth(uv);
  if(z>65.)discard;
  float worldpix=scaleY*z/resolution.y;
  float seed=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
  float oc=0.;
  vec2 dir=vec2(cos(seed*6.28),sin(seed*6.28));
  mat2 rot=mat2(-.73737,.67549,-.67549,-.73737);
  for(int i=0;i<14;i++){
    float r=(float(i)+.4+seed)/14.;
    float radius=.012+.42*r*r;
    vec2 off=dir*max(1.2,radius/worldpix)/resolution;
    vec2 delta=(z-vec2(depth(uv+off),depth(uv-off))-.002)/radius;
    vec2 coverage=delta/sqrt(delta*delta+vec2(1.));
    coverage*=vec2(1.)-smoothstep(vec2(.245),vec2(.91),abs(delta)*radius);
    oc+=clamp(coverage.x+coverage.y-.062,0.,1.0);
    dir=rot*dir;
  }
  gl_FragColor=vec4(.006,.02,.028,clamp(oc*.078,0.,.58));
}
