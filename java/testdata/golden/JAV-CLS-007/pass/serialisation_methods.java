// java-kind: library

package com.example;

public class SerialisationMethods {
    private void readObject(java.io.ObjectInputStream in) {}

    private void readObjectNoData() {}

    private Object readResolve() {
        return this;
    }

    private void writeObject(java.io.ObjectOutputStream out) {}

    private Object writeReplace() {
        return this;
    }
}
