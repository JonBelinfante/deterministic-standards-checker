// java-kind: library

package com.example;

public abstract class AssignmentInLambdaOrClassBody {
    private String last;

    abstract boolean any(java.util.function.Predicate<String> test);

    abstract boolean accepts(Runnable task);

    abstract void step();

    void run() {
        if (any(item -> (last = item) != null)) {
            step();
        }
        if (any(item -> {
            last = item;
            return true;
        })) {
            step();
        }
        if (accepts(new Runnable() {
            @Override
            public void run() {
                last = "x";
            }
        })) {
            step();
        }
    }
}
