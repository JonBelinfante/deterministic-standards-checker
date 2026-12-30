// java-kind: library

package com.example;

import java.io.IOException;
import java.io.ObjectInputStream;

public class TypeUseOnly {
    private final ObjectInputStream stream;

    public TypeUseOnly(ObjectInputStream stream) {
        this.stream = stream;
    }

    public Object read() throws IOException, ClassNotFoundException {
        return stream.readObject();
    }

    public Class<?> type() {
        return ObjectInputStream.class;
    }
}
