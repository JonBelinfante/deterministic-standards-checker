// java-kind: library

package com.example;

public enum InnerBodiesUsed {
    ONE {
        private int count;

        private int twice() {
            return count * 2;
        }

        @Override
        int value() {
            return twice();
        }
    };

    abstract int value();

    int run() {
        class Local {
            private int total;

            int get() {
                return total;
            }
        }
        Runnable task = new Runnable() {
            private int calls;

            @Override
            public void run() {
                calls = calls + 1;
            }
        };
        task.run();
        return new Local().get();
    }
}
