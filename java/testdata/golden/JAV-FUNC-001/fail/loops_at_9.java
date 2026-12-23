// java-kind: library

package com.example;

public class LoopsAt9 {
    void repeat(int n) {
        for (int index = 0; index < n; index++) {
            if (index == 1) {
                step();
            }
            if (index == 2) {
                step();
            }
            if (index == 3) {
                step();
            }
            if (index == 4) {
                step();
            }
            if (index == 5) {
                step();
            }
            if (index == 6) {
                step();
            }
            if (index == 7) {
                step();
            }
        }
    }

    void visit(int[] items) {
        for (int item : items) {
            if (item == 1) {
                step();
            }
            if (item == 2) {
                step();
            }
            if (item == 3) {
                step();
            }
            if (item == 4) {
                step();
            }
            if (item == 5) {
                step();
            }
            if (item == 6) {
                step();
            }
            if (item == 7) {
                step();
            }
        }
    }

    void drain(int n) {
        while (n > 0) {
            if (n == 1) {
                step();
            }
            if (n == 2) {
                step();
            }
            if (n == 3) {
                step();
            }
            if (n == 4) {
                step();
            }
            if (n == 5) {
                step();
            }
            if (n == 6) {
                step();
            }
            if (n == 7) {
                step();
            }
            n = n - 1;
        }
    }

    void step() {
    }
}
