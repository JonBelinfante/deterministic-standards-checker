// java-kind: library

package com.example;

public class StaticInitialiserNotJudged {
    private static int count;

    static {
        if (count > 0) {
            if (count > 1) {
                if (count > 2) {
                    if (count > 3) {
                        step();
                    }
                }
            }
        }
    }

    static void step() {
    }
}
