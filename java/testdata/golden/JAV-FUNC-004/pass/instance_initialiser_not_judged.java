// java-kind: library

package com.example;

public class InstanceInitialiserNotJudged {
    private int count;

    {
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

    void step() {
    }
}
