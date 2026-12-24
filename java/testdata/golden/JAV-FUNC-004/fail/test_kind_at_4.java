// java-kind: test

package com.example;

public class TestKindAt4Test {
    void checksDepth(int n) {
        if (n > 0) {
            if (n > 1) {
                if (n > 2) {
                    if (n > 3) {
                        step();
                    }
                }
            }
        }
    }

    void step() {
    }
}
