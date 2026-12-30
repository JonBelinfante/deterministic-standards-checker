// java-kind: library

package com.example;

import java.io.IOException;
import java.io.InputStream;
import java.io.ObjectInputStream;

public class NamedSubclass {
    public Object read(InputStream in) throws IOException, ClassNotFoundException {
        try (Checked stream = new Checked(in)) {
            return stream.readObject();
        }
    }

    private static final class Checked extends ObjectInputStream {
        Checked(InputStream in) throws IOException {
            super(in);
        }
    }
}
