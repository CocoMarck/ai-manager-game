\version "2.24.0"

\header {
  title = "Death Theme"
  tagline = ##f
}

melody = \relative c'' {
  \key a \minor
  \tempo 4 = 72
  \repeat volta 2 {
    a4 g e d |
    c2 b2 |
    a4 g e d |
    e2. r4 |
    a4 g e d |
    c2 b2 |
    a4 c b gis |
    a2. r4 |
  }
}

pad = \relative c' {
  \key a \minor
  \repeat volta 2 {
    a2 e'2 |
    d2 g,2 |
    a2 e'2 |
    b2 e,2 |
    a2 e'2 |
    d2 g,2 |
    c2 gis'2 |
    a2. r4 |
  }
}

bass = \relative c, {
  \clef bass
  \key a \minor
  \repeat volta 2 {
    a2 e2 |
    d2 g,2 |
    a2 e2 |
    e2 b'2 |
    a2 e2 |
    d2 g,2 |
    f2 gis2 |
    a2. r4 |
  }
}

\score {
  <<
    \new Staff \with { midiInstrument = #"lead 2 (sawtooth)" } { \melody }
    \new Staff \with { midiInstrument = #"string ensemble 1" } { \pad }
    \new Staff \with { midiInstrument = #"acoustic bass" } { \bass }
  >>
  \midi { }
  \layout { }
}
