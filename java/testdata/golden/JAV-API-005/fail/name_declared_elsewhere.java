// java-kind: library

package com.example;

public class NameDeclaredElsewhere {
    public void first(Runtime runtime) {
    }

    public void second(Shell runtime) throws Exception {
        runtime.exec("ls");
    }
}
