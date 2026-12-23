// java-kind: library

package com.example;

public class CatchAt8 {
    void run(int n) {
        try {
            step();
        } catch (IllegalStateException error) {
            step();
        } catch (IllegalArgumentException | NullPointerException error) {
            step();
        } finally {
            step();
        }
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
    }

    void step() {
    }
}
