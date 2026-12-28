// java-kind: library

package com.example;

import java.io.IOException;
import java.io.InputStream;
import java.io.ObjectInputStream;

public class TryWithResources {
    public Object read(InputStream in) throws IOException, ClassNotFoundException {
        try (ObjectInputStream stream = new ObjectInputStream(in)) {
            return stream.readObject();
        }
    }
}
