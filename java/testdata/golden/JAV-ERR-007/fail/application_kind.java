// java-kind: application

package com.example;

public class ApplicationKind {
    public int run() {
        try {
            work();
        } finally {
            return 1;
        }
    }

    private void work() {
    }
}
