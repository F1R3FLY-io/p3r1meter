Theory W() {
  Types { E; }
  Exports { E; }
  Terms {
    A . |- "a" : E;
    B . |- "b" : E;
    Wrap . e:E |- "w" "(" e ")" : E;
  }
}
