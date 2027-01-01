uniform sampler2D mirror;
uniform vec2 resolution,extent;
uniform float openBase;
varying vec3 wp;
float gaussian(vec2 d){return exp(-dot(d,d));}
void main(){
  vec2 p=wp.xz;
  float side=gaussian((p-vec2(-4.,-2.))/vec2(5.,4.));
  float back=gaussian((p-vec2(2.1,-3.5))/vec2(5.8,2.85));
  float pool=gaussian((p-vec2(3.,.3))/vec2(7.,6.5));
  vec3 col=vec3(.018,.047,.083)+vec3(.04,.085,.123)*pool+vec3(.175,.25,.293)*side+vec3(.21,.31,.36)*back;
  float d=length(max(abs(p)-extent,vec2(0.)));
  float occ=mix(1.-.64*exp(-d*3.4)-.27*exp(-d*.86),1.-.78*gaussian(p/(extent*1.12)),smoothstep(.0,.75,openBase));
  col*=occ;
  vec2 uv=gl_FragCoord.xy/resolution;
  vec4 refl=textureLod(mirror,uv,1.15+min(4.,d*1.1));
  vec3 reflected=pow(max(vec3(0.),refl.rgb),vec3(.52));
  col=col*(1.-.5*refl.a)+mix(.42,.241,openBase)*reflected*exp(-d*.58);
  col+=.008*(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5);
  gl_FragColor=vec4(col,1.);
}
