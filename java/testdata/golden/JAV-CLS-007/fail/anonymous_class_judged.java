// java-kind: library

package com.example;

public class AnonymousClassJudged {
    Runnable task() {
        return new Runnable() {
            private int unused;

            private int idle() {
                return 0;
            }

            @Override
            public void run() {}
        };
    }
}
