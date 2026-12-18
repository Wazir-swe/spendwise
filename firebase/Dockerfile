# Firebase Emulator Suite in a container.
# The emulators need Node.js (for firebase-tools) AND Java 21 (the Firestore emulator is a Java program).
# We borrow the Java runtime from the official Temurin image and put it into a Node image.

FROM eclipse-temurin:21-jre AS java

FROM node:22-slim
COPY --from=java /opt/java/openjdk /opt/java/openjdk
ENV JAVA_HOME=/opt/java/openjdk
ENV PATH="${JAVA_HOME}/bin:${PATH}"

RUN npm install -g firebase-tools@16

WORKDIR /firebase
COPY firebase.json .firebaserc firestore.rules ./

# Download the emulator files at build time, so container start-up is fast.
RUN firebase setup:emulators:firestore && firebase setup:emulators:ui

# 8081 = Firestore emulator, 4000 = Emulator UI (a website to browse your data)
# 4400 = emulator hub, 9150 = live updates for the UI
EXPOSE 8081 4000 4400 9150

# "demo-" project IDs never touch real Google Cloud: perfect for learning, no account needed.
CMD ["firebase", "emulators:start", "--project", "demo-spendwise", "--only", "firestore"]
