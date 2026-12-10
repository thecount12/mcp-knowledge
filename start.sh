chmod +x sync_docs.sh
./sync_docs.sh

# Point to your compiled POSIX Lux binaries
export LUXCHECK_BIN="$HOME/src/lux/posix/luxcheck"
export LUXLINT_BIN="$HOME/src/lux/posix/luxlint"

# Start the server
uvicorn server:app --host 127.0.0.1 --port 8000


