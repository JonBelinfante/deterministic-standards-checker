// java-kind: library

package com.example;

import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;

public class NoDeserialisation {
    public int read(InputStream in) throws IOException {
        DataInputStream data = new DataInputStream(in);
        return data.readInt();
    }
}
