// java-kind: library

package com.example;

public class QualifiedInnerCreation {
    public Object create(Outer outer, Runnable task) {
        return outer.new Thread(task);
    }
}
