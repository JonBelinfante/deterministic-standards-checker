// java-kind: library

package com.example;

import java.io.BufferedInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.ObjectInputStream;

public class NestedArgument {
    public ObjectInputStream open(InputStream in) throws IOException {
        return new ObjectInputStream(new BufferedInputStream(in));
    }
}
