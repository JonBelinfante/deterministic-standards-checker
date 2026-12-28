// java-kind: library

package com.example;

public class LocalClassJudged {
    int run() {
        class Local {
            private int unused;

            private int idle() {
                return 0;
            }
        }
        return 0;
    }
}
