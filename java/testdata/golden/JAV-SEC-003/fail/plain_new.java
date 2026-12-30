// java-kind: library

package com.example;

import java.io.IOException;
import java.io.InputStream;
import java.io.ObjectInputStream;

public class PlainNew {
    public ObjectInputStream open(InputStream in) throws IOException {
        return new ObjectInputStream(in);
    }
}
