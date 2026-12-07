:- encoding(utf8).
:- ensure_loaded([canciones, artistas, likes]).

:- dynamic ruta_base/1.
:- prolog_load_context(directory, Dir),
   retractall(ruta_base(_)),
   assertz(ruta_base(Dir)).

archivo_audio(Titulo, Ruta) :-
    cancion(Titulo, _, _, _, _),
    atomic_list_concat(['musica/', Titulo, '.flac'], Ruta).

archivo_portada(Titulo, Ruta) :-
    cancion(Titulo, _, _, _, _),
    atomic_list_concat(['portadas/', Titulo, '.jpg'], Ruta).

formato_tiempo(Segundos, Minutos, Resto) :-
    Minutos is Segundos // 60,
    Resto is Segundos mod 60.

contiene_texto(_, '') :- !.
contiene_texto(Texto, Sub) :-
    downcase_atom(Texto, TLow),
    downcase_atom(Sub, SLow),
    sub_atom(TLow, _, _, _, SLow).

buscar_cancion(TextoRaw, Titulo, Artista, Album, Anio, Duracion) :-
    ( number(TextoRaw) -> atom_number(Texto, TextoRaw) ; Texto = TextoRaw ),
    cancion(Titulo, Artista, Album, Anio, Duracion),
    atom_number(AnioAtom, Anio),
    once((
        Texto = ''
    ;   contiene_texto(Titulo, Texto)
    ;   contiene_texto(Artista, Texto)
    ;   contiene_texto(Album, Texto)
    ;   contiene_texto(AnioAtom, Texto)
    )).

cancion_desde(AnioMin, Titulo, Anio) :-
    cancion(Titulo, _, _, Anio, _),
    Anio >= AnioMin.

cancion_larga(Titulo, Duracion) :-
    cancion(Titulo, _, _, _, Duracion),
    Duracion >= 240.

cancion_de_artista(Artista, Titulo) :-
    artista(Artista),
    cancion(Titulo, ArtCampo, _, _, _),
    contiene_texto(ArtCampo, Artista).

colaboran(A1, A2, Titulo) :-
    cancion(Titulo, ArtCampo, _, _, _),
    artista(A1),
    artista(A2),
    A1 @< A2,
    contiene_texto(ArtCampo, A1),
    contiene_texto(ArtCampo, A2).

mismo_artista(T1, T2) :-
    cancion(T1, Artista, _, _, _),
    cancion(T2, Artista, _, _, _),
    T1 \= T2.

mismo_album(T1, T2) :-
    cancion(T1, _, Album, _, _),
    cancion(T2, _, Album, _, _),
    T1 \= T2.

no_favorita(Titulo) :-
    cancion(Titulo, _, _, _, _),
    \+ le_gusta(Titulo).

guardar_likes :-
    ruta_base(Dir),
    atomic_list_concat([Dir, '/likes.pl'], Ruta),
    open(Ruta, write, Stream, [encoding(utf8)]),
    write(Stream, ':- encoding(utf8).\n'),
    write(Stream, ':- dynamic le_gusta/1.\n\n'),
    forall(le_gusta(T), (writeq(Stream, le_gusta(T)), write(Stream, '.\n'))),
    close(Stream).

dar_like(Titulo) :-
    cancion(Titulo, _, _, _, _),
    \+ le_gusta(Titulo),
    assertz(le_gusta(Titulo)),
    guardar_likes.

quitar_like(Titulo) :-
    retract(le_gusta(Titulo)),
    guardar_likes.

toggle_like(Titulo, quitado) :- quitar_like(Titulo), !.
toggle_like(Titulo, agregado) :- dar_like(Titulo).

contar_lista([], 0).
contar_lista([_|Cola], Total) :-
    contar_lista(Cola, Sub),
    Total is Sub + 1.

duracion_lista([], 0).
duracion_lista([Titulo|Resto], Total) :-
    cancion(Titulo, _, _, _, Dur),
    duracion_lista(Resto, Sub),
    Total is Dur + Sub.

resumen_likes(Cantidad, TotalSeg) :-
    findall(T, le_gusta(T), Lista),
    contar_lista(Lista, Cantidad),
    duracion_lista(Lista, TotalSeg).
