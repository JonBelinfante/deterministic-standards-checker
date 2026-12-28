// java-kind: library

package com.example;

import java.io.IOException;
import java.io.ObjectOutputStream;
import java.io.OutputStream;

public class OtherStreams {
    public Object write(OutputStream out) throws IOException {
        ObjectOutputStream stream = new ObjectOutputStream(out);
        Object factory = new ObjectInputStreamFactory(out);
        return java.util.List.of(stream, factory);
    }
}
