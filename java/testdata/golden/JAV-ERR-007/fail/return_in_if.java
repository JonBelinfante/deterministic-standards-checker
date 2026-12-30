// java-kind: library

package com.example;

public class ReturnInIf {
    public int run(boolean flag) {
        try {
            work();
        } finally {
            if (flag) {
                return 1;
            }
        }
        return 0;
    }

    private void work() {
    }
}
