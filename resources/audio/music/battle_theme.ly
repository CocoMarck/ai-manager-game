\version "2.24.0"

\header {
  title = "Battle Theme"
  tagline = ##f
}

melody = \relative c'' {
  \key a \minor
  a8 r c r e r c a |
  g8 r bes r d r bes g |
  f8 r a r c r a f |
  e8 gis b e d b gis e |
  a8 c e c a r e' c |
  g8 bes d bes g r d' bes |
  f8 a c a f' e c a |
  b8 gis e gis a4 r4 |
  a8 r c r e r c a |
  g8 r bes r d r bes g |
  f8 r a r c r a f |
  e8 gis b e d b gis e |
  a8 c e c a r e' c |
  g8 bes d bes g r d' bes |
  f8 a c a f' e c a |
  b8 gis e gis a2 |
}

bassline = \relative c, {
  \clef bass
  \key a \minor
  a8 a r a c a r c |
  g8 g r g bes g r g |
  f8 f r f a f r a |
  e8 e g e gis e b' gis |
  a8 a r a c a r c |
  g8 g r g bes g d' g, |
  f8 f r f a c a f |
  e8 gis b gis e e r4 |
  a8 a r a c a r c |
  g8 g r g bes g r g |
  f8 f r f a f r a |
  e8 e g e gis e b' gis |
  a8 a r a c a r c |
  g8 g r g bes g d' g, |
  f8 f r f a c a f |
  e8 gis b gis a2 |
}

drumpart = \drummode {
  bd8 hh sn hh bd8 hh sn hh |
  bd8 hh sn hh bd8 bd sn hh |
  bd8 hh sn hh bd8 hh sn hh |
  bd8 hh sn hh bd8 sn16 sn sn8 hh |
  bd8 hh sn hh bd8 hh sn hh |
  bd8 hh sn hh bd8 bd sn hh |
  bd8 hh sn hh bd8 hh sn bd |
  bd8 sn bd sn sn16 sn sn16 sn sn4 |
  bd8 hh sn hh bd8 hh sn hh |
  bd8 hh sn hh bd8 bd sn hh |
  bd8 hh sn hh bd8 hh sn hh |
  bd8 hh sn hh bd8 sn16 sn sn8 hh |
  bd8 hh sn hh bd8 hh sn hh |
  bd8 hh sn hh bd8 bd sn hh |
  bd8 hh sn hh bd8 hh sn bd |
  bd8 sn bd sn bd4 r4 |
}

\score {
  <<
    \new Staff \with { midiInstrument = #"synth bass 1" } {
      \tempo 4 = 170
      \bassline
    }
    \new Staff \with { midiInstrument = #"lead 1 (square)" } {
      \tempo 4 = 170
      \melody
    }
    \new DrumStaff {
      \drumpart
    }
  >>
  \midi { }
  \layout { }
}
