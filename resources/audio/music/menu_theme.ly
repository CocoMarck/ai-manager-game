\version "2.24.0"

\header {
  title = "Menu Theme"
  tagline = ##f
}

melody = \relative c'' {
  \key c \major
  \tempo 4 = 92
  \repeat volta 2 {
    g4 e8 g c4 b8 a |
    g4 e c2 |
    a'4 f8 a c4 b8 a |
    g2. r4 |
    e4 g8 c e4 d8 c |
    b4 g d2 |
    f4 a8 c b4 d |
    c2. r4 |
  }
}

bass = \relative c {
  \clef bass
  \key c \major
  \repeat volta 2 {
    c4 r g r |
    c4 r g r |
    f4 r c' r |
    g4 r d r |
    c4 r e r |
    g4 r d r |
    f4 r g r |
    c4 g c r |
  }
}

\score {
  <<
    \new Staff \with { midiInstrument = #"electric piano 1" } { \melody }
    \new Staff \with { midiInstrument = #"acoustic bass" } { \bass }
  >>
  \midi { }
  \layout { }
}
