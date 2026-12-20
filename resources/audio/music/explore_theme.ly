\version "2.24.0"

\header {
  title = "Explore Theme"
  tagline = ##f
}

melody = \relative c'' {
  \key g \major
  \tempo 4 = 104
  \repeat volta 2 {
    g8 a b d b4 a |
    g8 a b d e4 d |
    c8 d e g e4 d |
    b8 c d b a4 g |
    g8 a b d b4 a |
    g8 a b d e4 d |
    c8 d e g a4 b |
    g2. r4 |
  }
}

bass = \relative c, {
  \clef bass
  \key g \major
  \repeat volta 2 {
    g4 r d r |
    g4 r d r |
    c4 r g' r |
    d4 r g, r |
    g4 r d r |
    g4 r d r |
    c4 r e r |
    g4 d g r |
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
