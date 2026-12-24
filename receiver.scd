(
s.waitForBoot({
// 1. Синтезатор непрерывного пространства (Memory Drone + Granular Consciousness)
SynthDef(\medievalSpace, {
arg out = 0, freq = 110, cutoff = 800, density = 6, decay = 3.0, amp = 0.25;
var drone, grains, env, sig;
// Слой 1: Глубокий модальный дрон (память)
drone = Mix.fill(4, { |i|
    var detune = LFNoise1.kr(0.1).range(0.992, 1.008);
    SinOsc.ar(freq * (i + 1) * 0.5 * detune, 0, 1 / (i + 1.5));
});
drone = RLPF.ar(drone, cutoff.lag(1.5), 0.35);

// Слой 2: Гранулярные микро-импульсы (движение мысли / текста)
grains = Dust.ar(density.lag(0.8)) * WhiteNoise.ar(0.6);
grains = BPF.ar(grains, (cutoff * 1.5).clip(200, 5000), 0.15, 3.0);

sig = (drone * 0.6) + (grains * 0.4);
sig = FreeVerb2.ar(sig, sig, mix: 0.55, room: (decay / 6.0).clip(0.2, 0.95), damp: 0.4);

Out.ar(out, sig * amp);
}).add;
// 2. Синтезатор резонансного колокола (пунктуация / акценты)
SynthDef(\sacredBell, {
arg out = 0, freq = 220, decay = 4.0, amp = 0.18;
var sig, env;
env = EnvGen.kr(Env.perc(0.01, decay, 1, -4), doneAction: 2);
sig = Mix.fill(5, { |i|
var partials = [1.0, 2.0, 2.42, 3.01, 4.18];
SinOsc.ar(freq * partials[i], 0, 1 / (i + 1));
});
sig = Pan2.ar(sig * env * amp, LFNoise1.kr(0.5).range(-0.6, 0.6));
Out.ar(out, sig);
}).add;
s.sync;
// Запуск основного фонового процесса
~spaceSynth = Synth(\medievalSpace);
// OSC-приемники команд от Python
OSCdef(\setFilter, { |msg|
~spaceSynth.set(\cutoff, msg[1]);
}, '/atlas/filter');
OSCdef(\setDensity, { |msg|
~spaceSynth.set(\density, msg[1]);
}, '/atlas/density');
OSCdef(\setDecay, { |msg|
~spaceSynth.set(\decay, msg[1]);
}, '/atlas/decay');
OSCdef(\triggerBell, { |msg|
Synth(\sacredBell, [\freq, msg[1], \decay, 4.5]);
}, '/atlas/bell');
"EchoForma OSC Receiver ready on port 57120.".postln;
});
)
