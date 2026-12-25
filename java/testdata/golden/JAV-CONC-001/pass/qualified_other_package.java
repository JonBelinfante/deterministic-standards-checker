// java-kind: library

package com.example;

public class QualifiedOtherPackage {
    private static class Worker extends com.example.concurrent.Thread {
    }

    public Object create() {
        return new com.example.concurrent.Thread();
    }
}
