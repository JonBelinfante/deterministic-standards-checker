// java-kind: library

package com.example;

public class ThrowInAnonymousClassInCatch {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            Runnable task = new Runnable() {
                @Override
                public void run() {
                    throw new RuntimeException("failed");
                }
            };
            task.run();
        }
    }

    private void work() {
    }
}
