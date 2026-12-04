# Isomorphism between graphs  

This project solves Isomorphism between graphs via. encoding it into CNF and using SAT solver [Glucose](https://www.labri.fr/perso/lsimon/research/glucose/).

# Documentation

## Problem description
For two undirected graphs that have same number of vertices and edges we determine if there is bijection f: V1 -> V2 and if and only if the edge (u1, u2) in graph 1 exists (f(u1), f(u2)) in graph 2

## Problem definition
In the input file .in we have only integers, on the first line number of vertices n and number of edges m, then there is m lines for graph number 1 where one line is one edge containing two distinct vertices, then the graph 2
Vertices are indexed from 0 to n-1
```
Valid input example where n=4, m=3:
4 3
0 1
1 2
2 3
3 2
2 0
0 1
```

## Encoding
We are encoding by using n * n variables each representing that vertex u from graph 1 is mapped to vertex v in graph 2.
First we check if there is same number of unique undirected edges if not the problem is UNSAT

For each vertex we check if there is at least one in the second graph, in both directions
For each vertex we check if there is at most one in second graph, in both directions
And for edge check we use for every edge (u1, u2) in graph 1 we take every v1 in graph 2 and if u1 maps to v1, then u2 must map to one of the neighbors of v1 NOT (u1, v1) OR (u2, neighbor of v1) ...

for input m=5, n=5, by transtioning to this encoding from trivial one we saved 50 clauses

## User documentation


Basic usage: 
```
python3 script.py [-h] [-i INPUT] [-o OUTPUT] [-s SOLVER] [-v {0,1}]
```

Command-line options:

* `-h`, `--help` : Show a help message and exit.
* `-i INPUT`, `--input INPUT` : The instance file. Default: "input.in".
* `-o OUTPUT`, `--output OUTPUT` : Output file for the DIMACS format (i.e. the CNF formula).
* `-s SOLVER`, `--solver SOLVER` : The SAT solver to be used.
*  `-v {0,1}`, `--verb {0,1}` :  Verbosity of the SAT solver used.

## Example instances
```
input-sat.in
SAT
Number of clauses: 80
CPU time: 0.000688 s

input-unsat.in
UNSATISFIABLE
Number of clauses: 80
CPU time: 0.000844 s

input-hard-sat.in
SAT
Number of clauses: 64320800
CPU time: 6.54594 s
Total time: 1m 56s
```

## Experiments

Generate clauses takes much more time than solving it by Glucose, eg. input-hard-sat.in