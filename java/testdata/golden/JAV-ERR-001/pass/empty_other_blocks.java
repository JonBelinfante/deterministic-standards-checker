// java-kind: library

package com.example;

public class EmptyOtherBlocks {
    public void run(Runnable task, boolean flag) {
        if (flag) {
        } else {
        }
        try {
            task.run();
        } finally {
        }
        Runnable none = () -> { };
        none.run();
    }

    public void idle() {
    }
}
