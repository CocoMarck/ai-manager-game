\version "2.24.0"

\header {
  title = "Escape Theme"
  tagline = ##f
}

lead = \relative c'' {
  \key d \minor
  \tempo 4 = 160
  \repeat volta 2 {
    d8 r a' r f d r a' |
    f8 d r a' f d a c |
    d8 r a' r f d r a' |
    bes8 a f d e c a4 |
    d8 r a' r f d r a' |
    f8 d r a' f d a c |
    bes8 r f' r d bes r f' |
    a8 g f e d4 r4 |
  }
}

delay = \relative c'' {
  \key d \minor
  \repeat volta 2 {
    r8 d8 r a' r f d r |
    a'8 f d r a' f d a |
    r8 d8 r a' r f d r |
    a'8 bes a f d e c a |
    r8 d8 r a' r f d r |
    a'8 f d r a' f d a |
    r8 bes8 r f' r d bes r |
    f'8 a g f e d4 r8 |
  }
}

bass = \relative c {
  \clef bass
  \key d \minor
  \repeat volta 2 {
    d8 d r d d d r a |
    d8 d r d f d a c |
    d8 d r d d d r a |
    bes8 bes r bes c c a a |
    d8 d r d d d r a |
    d8 d r d f d a c |
    bes8 bes r bes bes bes r f |
    a8 a c c d4 r4 |
  }
}

\score {
  <<
    \new Staff \with { midiInstrument = #"lead 2 (sawtooth)" midiMinimumVolume = #0.7 midiMaximumVolume = #0.9 } { \lead }
    \new Staff \with { midiInstrument = #"lead 1 (square)" midiMinimumVolume = #0.25 midiMaximumVolume = #0.45 } { \delay }
    \new Staff \with { midiInstrument = #"synth bass 1" } { \bass }
  >>
  \midi { }
  \layout { }
}
