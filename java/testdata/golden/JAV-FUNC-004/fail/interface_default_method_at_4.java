// java-kind: library

package com.example;

public interface InterfaceDefaultMethodAt4 {
    default void run(int n) {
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

    void step();
}
