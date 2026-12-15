g++ -w -O3 -march=native -ffast-math -fopenmp cafe.cpp -o cafe && time ./cafe 624 675 740 792 862 950 996 1128 1228 1344 && python review.py
