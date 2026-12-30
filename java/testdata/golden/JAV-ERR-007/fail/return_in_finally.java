// java-kind: library

package com.example;

public class ReturnInFinally {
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
