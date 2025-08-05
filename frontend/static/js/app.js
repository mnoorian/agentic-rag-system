class AgenticRAGApp {
    constructor() {
        this.initializeElements();
        this.bindEvents();
        this.sessionId = this.generateSessionId();
        this.currentTab = 'upload';
    }

    initializeElements() {
        // Tab elements
        this.tabButtons = document.querySelectorAll('.tab-button');
        this.tabContents = document.querySelectorAll('.tab-content');
        
        // Upload tab elements
        this.uploadArea = document.getElementById('uploadArea');
        this.fileInput = document.getElementById('fileInput');
        this.uploadList = document.getElementById('uploadList');
        this.pipelineStatus = document.getElementById('pipelineStatus');
        this.processingProgress = document.getElementById('processingProgress');
        this.progressPercentage = document.getElementById('progressPercentage');
        this.progressFill = document.getElementById('progressFill');
        this.processingMessage = document.getElementById('processingMessage');
        
        // Chunk size configuration elements
        this.chunkSizeSlider = document.getElementById('chunkSizeSlider');
        this.chunkSizeValue = document.getElementById('chunkSizeValue');
        this.chunkOverlapSlider = document.getElementById('chunkOverlapSlider');
        this.chunkOverlapValue = document.getElementById('chunkOverlapValue');
        this.presetButtons = document.querySelectorAll('.preset-btn');
        
        // Database tab elements
        this.databaseStatus = document.getElementById('databaseStatus');
        this.refreshDbStatus = document.getElementById('refreshDbStatus');
        this.cleanDbBtn = document.getElementById('cleanDbBtn');
        this.collectionsExplorer = document.getElementById('collectionsExplorer');
        this.exploreCollectionsBtn = document.getElementById('exploreCollectionsBtn');
        this.showEmbeddingsBtn = document.getElementById('showEmbeddingsBtn');
        this.collectionSelector = document.getElementById('collectionSelector');
        this.loadCollectionDetails = document.getElementById('loadCollectionDetails');
        this.collectionDetails = document.getElementById('collectionDetails');
        this.searchQuery = document.getElementById('searchQuery');
        this.testSearchBtn = document.getElementById('testSearchBtn');
        this.searchResults = document.getElementById('searchResults');
        this.embeddingsInfo = document.getElementById('embeddingsInfo');
        
        // Chat tab elements
        this.chatMessages = document.getElementById('chatMessages');
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendButton');


        
        // Stage elements
        this.stageLoading = document.getElementById('stageLoading');
        this.stageProcessing = document.getElementById('stageProcessing');
        this.stageIndexing = document.getElementById('stageIndexing');
        this.stageComplete = document.getElementById('stageComplete');
        this.stageLoadingDesc = document.getElementById('stageLoadingDesc');
        this.stageProcessingDesc = document.getElementById('stageProcessingDesc');
        this.stageIndexingDesc = document.getElementById('stageIndexingDesc');
        this.stageCompleteDesc = document.getElementById('stageCompleteDesc');
    }

    bindEvents() {
        // Tab switching events
        this.tabButtons.forEach(button => {
            button.addEventListener('click', () => {
                const tabName = button.getAttribute('data-tab');
                this.switchTab(tabName);
            });
        });

        // File upload events
        this.uploadArea.addEventListener('click', () => this.fileInput.click());
        this.uploadArea.addEventListener('dragover', this.handleDragOver.bind(this));
        this.uploadArea.addEventListener('drop', this.handleDrop.bind(this));
        this.fileInput.addEventListener('change', this.handleFileSelect.bind(this));

        // Chat events
        this.sendButton.addEventListener('click', this.sendMessage.bind(this));
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.sendMessage();
        });
        
        // Database events
        this.refreshDbStatus.addEventListener('click', () => this.loadDatabaseStatus());
        this.cleanDbBtn.addEventListener('click', () => this.cleanDatabase());
        this.exploreCollectionsBtn.addEventListener('click', () => this.exploreCollections());
        this.showEmbeddingsBtn.addEventListener('click', () => this.showEmbeddingsInfo());
        this.loadCollectionDetails.addEventListener('click', () => this.loadCollectionDetailsData());
        this.testSearchBtn.addEventListener('click', () => this.testSemanticSearch());
        
        // Chunk size configuration events
        this.chunkSizeSlider.addEventListener('input', (e) => {
            this.chunkSizeValue.textContent = e.target.value;
            this.updateChunkOverlap(e.target.value);
        });
        
        this.chunkOverlapSlider.addEventListener('input', (e) => {
            this.chunkOverlapValue.textContent = e.target.value;
        });
        
        this.presetButtons.forEach(btn => {
            btn.addEventListener('click', (e) => {
                const size = parseInt(e.target.dataset.size);
                this.setChunkSize(size);
            });
        });
        
        // Load initial data
        this.loadDatabaseStatus();
        

    }

    switchTab(tabName) {
        // Update tab buttons
        this.tabButtons.forEach(button => {
            button.classList.remove('active');
            if (button.getAttribute('data-tab') === tabName) {
                button.classList.add('active');
            }
        });

        // Update tab content
        this.tabContents.forEach(content => {
            content.classList.remove('active');
            if (content.id === `${tabName}-tab`) {
                content.classList.add('active');
            }
        });

        this.currentTab = tabName;

        // Load tab-specific data
        if (tabName === 'database') {
            this.loadDatabaseStatus();
        }
    }

    handleDragOver(e) {
        e.preventDefault();
        this.uploadArea.classList.add('dragover');
    }

    handleDrop(e) {
        e.preventDefault();
        this.uploadArea.classList.remove('dragover');
        const files = Array.from(e.dataTransfer.files);
        this.processFiles(files);
    }

    handleFileSelect(e) {
        const files = Array.from(e.target.files);
        this.processFiles(files);
    }

    async processFiles(files) {
        for (const file of files) {
            await this.uploadFile(file);
        }
    }

    async uploadFile(file) {
        const formData = new FormData();
        formData.append('file', file);

        // Get chunk configuration from UI
        const chunkConfig = this.getChunkConfig();
        formData.append('chunk_size', chunkConfig.chunkSize.toString());
        formData.append('chunk_overlap', chunkConfig.chunkOverlap.toString());

        // Add file to upload list
        const uploadItem = this.createUploadItem(file.name);
        this.uploadList.appendChild(uploadItem);

        try {
            const response = await fetch('/api/documents/upload', {
                method: 'POST',
                body: formData
            });

            if (response.ok) {
                const result = await response.json();
                this.updateUploadStatus(uploadItem, 'completed', 'Upload successful');
                this.startPipelineProcessing(result.id);
            } else {
                this.updateUploadStatus(uploadItem, 'error', 'Upload failed');
            }
        } catch (error) {
            this.updateUploadStatus(uploadItem, 'error', 'Upload failed');
            console.error('Upload error:', error);
        }
    }

    createUploadItem(filename) {
        const item = document.createElement('div');
        item.className = 'upload-item';
        item.innerHTML = `
            <span>${filename}</span>
            <span class="status uploading">Uploading...</span>
        `;
        return item;
    }

    updateUploadStatus(item, status, message) {
        const statusElement = item.querySelector('.status');
        statusElement.textContent = message;
        statusElement.className = `status ${status}`;
    }

    async startPipelineProcessing(documentId) {
        this.showProcessingProgress();
        this.updateProgress(0, 'Starting document processing...');
        this.resetStages();
        
        // Poll for status updates
        const pollInterval = setInterval(async () => {
            try {
                const response = await fetch(`/api/pipeline/status/${documentId}`);
                if (response.ok) {
                    const status = await response.json();
                    this.updateProgress(status.progress, status.message);
                    this.updateStages(status.progress, status.message);
                    
                    if (status.status === 'completed' || status.status === 'failed') {
                        clearInterval(pollInterval);
                        if (status.status === 'completed') {
                            this.completeProcessing(status);
                        } else {
                            this.errorProcessing(status);
                        }
                    }
                }
            } catch (error) {
                console.error('Status polling error:', error);
            }
        }, 2000);
    }
    
    showProcessingProgress() {
        this.processingProgress.style.display = 'block';
        this.pipelineStatus.style.display = 'none';
    }
    
    updateProgress(progress, message) {
        this.progressPercentage.textContent = `${Math.round(progress)}%`;
        this.progressFill.style.width = `${progress}%`;
        this.processingMessage.querySelector('p').textContent = message;
    }
    
    resetStages() {
        [this.stageLoading, this.stageProcessing, this.stageIndexing, this.stageComplete].forEach(stage => {
            stage.classList.remove('active', 'completed');
        });
    }
    
    updateStages(progress, message) {
        // Update stages based on actual backend progress values
        if (progress >= 0 && progress < 25) {
            // Initial stage - starting and loading
            this.stageLoading.classList.add('active');
            this.stageLoadingDesc.textContent = message;
        } else if (progress >= 25 && progress < 80) {
            // Processing stage - chunking and processing
            this.stageLoading.classList.remove('active');
            this.stageLoading.classList.add('completed');
            this.stageProcessing.classList.add('active');
            this.stageProcessingDesc.textContent = message;
        } else if (progress >= 80 && progress < 100) {
            // Indexing stage
            this.stageProcessing.classList.remove('active');
            this.stageProcessing.classList.add('completed');
            this.stageIndexing.classList.add('active');
            this.stageIndexingDesc.textContent = message;
        } else if (progress >= 100) {
            // Complete stage
            this.stageIndexing.classList.remove('active');
            this.stageIndexing.classList.add('completed');
            this.stageComplete.classList.add('active');
            this.stageCompleteDesc.textContent = message;
        }
    }
    
    completeProcessing(status) {
        this.stageComplete.classList.add('completed');
        this.stageCompleteDesc.textContent = 'Document successfully processed and indexed!';
        this.updateProgress(100, 'Processing complete! Document ready for querying.');
        
        // Show indexing method information
        let statusMessage = '<p>Document processing completed successfully!</p>';
        if (status.metadata && status.metadata.indexing_method) {
            const method = status.metadata.indexing_method;
            const isEmbeddings = status.metadata.using_embeddings;
            const icon = isEmbeddings ? '🔍' : '📄';
            const color = isEmbeddings ? '#10b981' : '#f59e0b';
            
            statusMessage += `
                <div style="margin-top: 15px; padding: 10px; background: ${color}15; border-left: 4px solid ${color}; border-radius: 4px;">
                    <p style="margin: 0; font-weight: bold; color: ${color};">
                        ${icon} Indexing Method: ${method}
                    </p>
                    <p style="margin: 5px 0 0 0; font-size: 14px; color: #666;">
                        ${isEmbeddings ? 'Using LlamaIndex with vector embeddings for semantic search' : 'Using simple document storage without embeddings'}
                    </p>
                </div>
            `;
        }
        
        // Hide progress after 3 seconds
        setTimeout(() => {
            this.processingProgress.style.display = 'none';
            this.pipelineStatus.style.display = 'block';
            this.pipelineStatus.innerHTML = statusMessage;
        }, 3000);
    }
    
    errorProcessing(status) {
        this.updateProgress(0, `Processing failed: ${status.message}`);
        this.processingMessage.style.background = '#fed7d7';
        this.processingMessage.style.color = '#c53030';
        
        // Hide progress after 5 seconds
        setTimeout(() => {
            this.processingProgress.style.display = 'none';
            this.pipelineStatus.style.display = 'block';
            this.pipelineStatus.innerHTML = '<p>Document processing failed. Please try again.</p>';
        }, 5000);
    }

    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message) return;

        // Add user message to chat
        this.addMessage(message, 'user');
        this.messageInput.value = '';
        this.sendButton.disabled = true;

        try {
            const response = await fetch('/api/chat/send', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    session_id: this.sessionId
                })
            });

            if (response.ok) {
                const result = await response.json();
                this.addMessage(result.response, 'assistant');
            } else {
                this.addMessage('Sorry, I encountered an error. Please try again.', 'assistant');
            }
        } catch (error) {
            this.addMessage('Sorry, I encountered an error. Please try again.', 'assistant');
            console.error('Chat error:', error);
        } finally {
            this.sendButton.disabled = false;
        }
    }

    addMessage(text, type) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}`;
        messageDiv.innerHTML = `<p>${text}</p>`;
        this.chatMessages.appendChild(messageDiv);
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }

    generateSessionId() {
        return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }
    
    async loadDatabaseStatus() {
        try {
            const response = await fetch('/api/database/status');
            if (response.ok) {
                const data = await response.json();
                this.displayDatabaseStatus(data);
            } else {
                this.displayDatabaseError('Failed to load database status');
            }
        } catch (error) {
            console.error('Error loading database status:', error);
            this.displayDatabaseError('Database connection error');
        }
    }
    
    displayDatabaseStatus(data) {
        const stats = data.statistics;
        
        let html = `
            <div class="db-overview">
                <div class="db-stat-card">
                    <h4>Status</h4>
                    <div class="stat-value">
                        <span class="db-health ${data.status}">${data.status}</span>
                    </div>
                    <div class="stat-label">Database Health</div>
                </div>
                <div class="db-stat-card">
                    <h4>Collections</h4>
                    <div class="stat-value">${stats.total_collections}</div>
                    <div class="stat-label">Total Collections</div>
                </div>
                <div class="db-stat-card">
                    <h4>Documents</h4>
                    <div class="stat-value">${stats.total_objects}</div>
                    <div class="stat-label">Indexed Documents</div>
                </div>
                <div class="db-stat-card">
                    <h4>Version</h4>
                    <div class="stat-value">${data.version}</div>
                    <div class="stat-label">Weaviate Version</div>
                </div>
            </div>
        `;
        
        if (stats.collections && stats.collections.length > 0) {
            html += '<div class="collections-list">';
            html += '<h3>Collections</h3>';
            
            stats.collections.forEach(collection => {
                const vectorizer = collection.vectorizer === 'none' ? 'Simple Storage' : collection.vectorizer;
                html += `
                    <div class="collection-item">
                        <h4>${collection.name}</h4>
                        <div class="collection-meta">
                            <span>📄 ${collection.object_count} documents</span>
                            <span>🔧 ${collection.properties} properties</span>
                            <span>🔍 ${vectorizer}</span>
                            <span>📊 ${collection.vector_index_type}</span>
                        </div>
                        <div class="collection-actions">
                            <button class="collection-action-btn clear-collection-btn" 
                                    onclick="app.clearCollection('${collection.name}')">
                                🗑️ Clear Documents
                            </button>
                            <button class="collection-action-btn delete-collection-btn" 
                                    onclick="app.deleteCollection('${collection.name}')">
                                ❌ Delete Collection
                            </button>
                        </div>
                    </div>
                `;
            });
            
            html += '</div>';
        }
        
        this.databaseStatus.innerHTML = html;
    }
    
    displayDatabaseError(message) {
        this.databaseStatus.innerHTML = `
            <div class="db-overview">
                <div class="db-stat-card">
                    <h4>Status</h4>
                    <div class="stat-value">
                        <span class="db-health error">Error</span>
                    </div>
                    <div class="stat-label">${message}</div>
                </div>
            </div>
        `;
    }
    
    async cleanDatabase() {
        if (!confirm('⚠️ Are you sure you want to delete ALL collections and documents? This action cannot be undone!')) {
            return;
        }
        
        try {
            this.cleanDbBtn.disabled = true;
            this.cleanDbBtn.textContent = '🗑️ Cleaning...';
            
            const response = await fetch('/api/database/collections', {
                method: 'DELETE'
            });
            
            if (response.ok) {
                const result = await response.json();
                alert(`✅ Database cleaned successfully!\n\nDeleted ${result.deleted_count} collections.`);
                this.loadDatabaseStatus(); // Refresh the display
            } else {
                const error = await response.json();
                alert(`❌ Error cleaning database: ${error.detail}`);
            }
        } catch (error) {
            console.error('Error cleaning database:', error);
            alert('❌ Failed to clean database. Please try again.');
        } finally {
            this.cleanDbBtn.disabled = false;
            this.cleanDbBtn.textContent = '🗑️ Clean All';
        }
    }
    
    async deleteCollection(collectionName) {
        if (!confirm(`⚠️ Are you sure you want to delete collection "${collectionName}"? This action cannot be undone!`)) {
            return;
        }
        
        try {
            const response = await fetch(`/api/database/collections/${encodeURIComponent(collectionName)}`, {
                method: 'DELETE'
            });
            
            if (response.ok) {
                const result = await response.json();
                alert(`✅ Collection "${collectionName}" deleted successfully!`);
                this.loadDatabaseStatus(); // Refresh the display
            } else {
                const error = await response.json();
                alert(`❌ Error deleting collection: ${error.detail}`);
            }
        } catch (error) {
            console.error('Error deleting collection:', error);
            alert('❌ Failed to delete collection. Please try again.');
        }
    }
    
    async clearCollection(collectionName) {
        if (!confirm(`⚠️ Are you sure you want to clear all documents from collection "${collectionName}"? This action cannot be undone!`)) {
            return;
        }
        
        try {
            const response = await fetch(`/api/database/collections/${encodeURIComponent(collectionName)}/clear`, {
                method: 'POST'
            });
            
            if (response.ok) {
                const result = await response.json();
                alert(`✅ Collection "${collectionName}" cleared successfully!\n\nCleared ${result.cleared_documents} documents.`);
                this.loadDatabaseStatus(); // Refresh the display
            } else {
                const error = await response.json();
                alert(`❌ Error clearing collection: ${error.detail}`);
            }
        } catch (error) {
            console.error('Error clearing collection:', error);
            alert('❌ Failed to clear collection. Please try again.');
        }
    }



    showLoading(element, message) {
        element.innerHTML = `<div class="loading"><p>${message}</p></div>`;
    }

    showError(element, message) {
        element.innerHTML = `<div class="error"><p>${message}</p></div>`;
    }

    // Enhanced Database Explorer Methods
    async exploreCollections() {
        try {
            this.showLoading(this.collectionsExplorer, 'Exploring collections...');
            
            const response = await fetch('/api/database/collections/explore');
            if (response.ok) {
                const data = await response.json();
                this.displayCollectionsExplorer(data);
            } else {
                this.showError(this.collectionsExplorer, 'Failed to explore collections');
            }
        } catch (error) {
            console.error('Error exploring collections:', error);
            this.showError(this.collectionsExplorer, 'Error exploring collections');
        }
    }

    displayCollectionsExplorer(data) {
        const { collections } = data;
        
        if (!collections || collections.length === 0) {
            this.collectionsExplorer.innerHTML = '<p>No collections found in the database.</p>';
            return;
        }

        let html = '<div class="collections-explorer-grid">';
        
        collections.forEach(collection => {
            const hasEmbeddings = collection.using_embeddings;
            const embeddingIcon = hasEmbeddings ? '🔍' : '📄';
            const embeddingStatus = hasEmbeddings ? 'With Embeddings' : 'Simple Storage';
            const embeddingColor = hasEmbeddings ? '#10b981' : '#f59e0b';
            
            // Create a better display name
            let displayName = collection.name;
            if (collection.name.startsWith('Document')) {
                const parts = collection.name.split('_');
                if (parts.length >= 2) {
                    const docId = parts[0].replace('Document', '');
                    displayName = `Document (${docId})`;
                }
            }
            
            html += `
                <div class="collection-explorer-card" data-collection="${collection.name}">
                    <div class="collection-header">
                        <h4>${displayName}</h4>
                        <span class="embedding-status" style="color: ${embeddingColor}">
                            ${embeddingIcon} ${embeddingStatus}
                        </span>
                    </div>
                    <div class="collection-original-file">
                        <span class="file-icon">📄</span>
                        <span class="original-filename">Loading...</span>
                    </div>
                    <div class="collection-stats">
                        <div class="stat">
                            <span class="stat-label">Objects:</span>
                            <span class="stat-value">${collection.object_count}</span>
                        </div>
                        <div class="stat">
                            <span class="stat-label">Processor:</span>
                            <span class="stat-value">${collection.processor}</span>
                        </div>
                        ${hasEmbeddings ? `
                            <div class="stat">
                                <span class="stat-label">Dimensions:</span>
                                <span class="stat-value">384</span>
                            </div>
                        ` : ''}
                    </div>
                    <div class="collection-actions">
                        <button class="action-btn" onclick="app.viewCollectionDetails('${collection.name}')">
                            📋 View Details
                        </button>
                        <button class="action-btn" onclick="app.testCollectionSearch('${collection.name}')">
                            🔍 Test Search
                        </button>
                    </div>
                </div>
            `;
        });
        
        html += '</div>';
        this.collectionsExplorer.innerHTML = html;
        
        // Populate collection selector
        this.populateCollectionSelector(collections);
        
        // Load original filenames for each collection
        this.loadOriginalFilenames(collections);
    }

    async showEmbeddingsInfo() {
        try {
            this.showLoading(this.embeddingsInfo, 'Loading embeddings information...');
            
            const response = await fetch('/api/database/embeddings/info');
            if (response.ok) {
                const data = await response.json();
                this.displayEmbeddingsInfo(data);
            } else {
                this.showError(this.embeddingsInfo, 'Failed to load embeddings information');
            }
        } catch (error) {
            console.error('Error loading embeddings info:', error);
            this.showError(this.embeddingsInfo, 'Error loading embeddings information');
        }
    }

    displayEmbeddingsInfo(data) {
        const { summary, collections } = data;
        
        let html = `
            <div class="embeddings-summary">
                <h4>Embeddings Summary</h4>
                <div class="embeddings-stats">
                    <div class="embedding-stat">
                        <span class="stat-label">Total Collections:</span>
                        <span class="stat-value">${summary.total_collections}</span>
                    </div>
                    <div class="embedding-stat">
                        <span class="stat-label">With Embeddings:</span>
                        <span class="stat-value">${summary.collections_with_embeddings}</span>
                    </div>
                    <div class="embedding-stat">
                        <span class="stat-label">Total Objects:</span>
                        <span class="stat-value">${summary.total_objects}</span>
                    </div>
                    <div class="embedding-stat">
                        <span class="stat-label">Embedding Model:</span>
                        <span class="stat-value">sentence-transformers/all-MiniLM-L6-v2</span>
                    </div>
                </div>
            </div>
        `;

        if (collections && collections.length > 0) {
            html += '<div class="embeddings-collections">';
            html += '<h4>Collection Embeddings Details</h4>';
            
            collections.forEach(collection => {
                if (collection.using_embeddings) {
                    html += `
                        <div class="embedding-collection-card">
                            <h5>${collection.name}</h5>
                            <div class="embedding-details">
                                <div class="embedding-detail">
                                    <span class="detail-label">Dimensions:</span>
                                    <span class="detail-value">${collection.embedding_dimensions}</span>
                                </div>
                                <div class="embedding-detail">
                                    <span class="detail-label">Vector Stats:</span>
                                    <span class="detail-value">Min: ${collection.vector_stats.min.toFixed(4)}, Max: ${collection.vector_stats.max.toFixed(4)}, Mean: ${collection.vector_stats.mean.toFixed(4)}</span>
                                </div>
                                <div class="embedding-detail">
                                    <span class="detail-value">Vector Preview: [${collection.vector_preview.join(', ')}]</span>
                                </div>
                            </div>
                        </div>
                    `;
                }
            });
            
            html += '</div>';
        }
        
        this.embeddingsInfo.innerHTML = html;
    }

    async loadCollectionDetailsData() {
        const selectedCollection = this.collectionSelector.value;
        
        if (!selectedCollection) {
            this.collectionDetails.innerHTML = '<p>Please select a collection first</p>';
            return;
        }
        
        try {
            this.showLoading(this.collectionDetails, 'Loading collection details...');
            
            const response = await fetch(`/api/database/collections/${encodeURIComponent(selectedCollection)}/details`);
            if (response.ok) {
                const data = await response.json();
                this.displayCollectionDetails(data);
            } else {
                this.showError(this.collectionDetails, 'Failed to load collection details');
            }
        } catch (error) {
            console.error('Error loading collection details:', error);
            this.showError(this.collectionDetails, 'Error loading collection details');
        }
    }

    displayCollectionDetails(data) {
        const { collection, documents } = data;
        
        // Extract original filename from the first document
        let originalFilename = 'Unknown';
        if (documents && documents.length > 0) {
            originalFilename = documents[0].original_filename || 'Unknown';
        }
        
        let html = `
            <div class="collection-details-header">
                <h4>${collection.name}</h4>
                <div class="collection-original-file-details">
                    <span class="file-icon">📄</span>
                    <span class="original-filename-details">Original File: ${originalFilename}</span>
                </div>
                <div class="collection-meta">
                    <span class="meta-item">📄 ${collection.object_count} documents</span>
                    <span class="meta-item">🔧 ${collection.properties} properties</span>
                    <span class="meta-item">🔍 ${collection.using_embeddings ? 'With Embeddings' : 'Simple Storage'}</span>
                </div>
            </div>
        `;

        if (documents && documents.length > 0) {
            html += '<div class="documents-list">';
            html += '<h5>Sample Documents</h5>';
            
            documents.forEach((doc, index) => {
                const content = doc.content || 'No content';
                const metadata = doc.metadata || 'No metadata';
                const hasEmbeddings = doc.embedding_dimensions > 0;
                const originalFilename = doc.original_filename || 'Unknown file';
                const chunkId = doc.chunk_id !== undefined && doc.chunk_id !== null ? doc.chunk_id : 'N/A';
                
                html += `
                    <div class="document-card">
                        <div class="document-header">
                            <span class="document-id">Document ${index + 1}</span>
                            <span class="document-chunk">Chunk ID: ${chunkId}</span>
                            ${hasEmbeddings ? '<span class="embedding-badge">🔍 Has Embeddings</span>' : ''}
                        </div>
                        <div class="document-source">
                            <strong>📄 Original File:</strong> ${originalFilename}
                        </div>
                        <div class="document-content">
                            <strong>Content:</strong><br>
                            <div class="content-preview">${content}</div>
                        </div>
                        <div class="document-metadata">
                            <strong>Metadata:</strong> ${metadata}
                        </div>
                        ${hasEmbeddings ? `
                            <div class="document-embeddings">
                                <strong>Embeddings:</strong> ${doc.embedding_dimensions} dimensions
                                <div class="vector-preview">Vector: [${doc.vector_preview.join(', ')}]</div>
                            </div>
                        ` : ''}
                    </div>
                `;
            });
            
            html += '</div>';
        }
        
        this.collectionDetails.innerHTML = html;
    }

    async testSemanticSearch() {
        const query = this.searchQuery.value.trim();
        
        if (!query) {
            this.searchResults.innerHTML = '<p>Please enter a search query</p>';
            return;
        }
        
        try {
            this.showLoading(this.searchResults, 'Performing semantic search...');
            
            const response = await fetch('/api/database/search/semantic', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ query: query })
            });
            
            if (response.ok) {
                const data = await response.json();
                this.displaySearchResults(data);
            } else {
                this.showError(this.searchResults, 'Failed to perform semantic search');
            }
        } catch (error) {
            console.error('Error performing semantic search:', error);
            this.showError(this.searchResults, 'Error performing semantic search');
        }
    }

    displaySearchResults(data) {
        const { query, results } = data;
        
        let html = `
            <div class="search-results-header">
                <h4>Search Results for: "${query}"</h4>
                <span class="results-count">${results.length} results found</span>
            </div>
        `;

        if (results.length === 0) {
            html += '<p>No results found for your query.</p>';
        } else {
            html += '<div class="search-results-list">';
            
            results.forEach((result, index) => {
                const content = result.content || 'No content';
                const distance = result.distance || 'N/A';
                const collection = result.collection || 'Unknown';
                const originalFilename = result.original_filename || 'Unknown file';
                const chunkId = result.chunk_id !== undefined && result.chunk_id !== null ? result.chunk_id : 'N/A';
                
                html += `
                    <div class="search-result-card">
                        <div class="result-header">
                            <span class="result-rank">#${index + 1}</span>
                            <span class="result-collection">📁 ${collection}</span>
                            <span class="result-distance">Distance: ${typeof distance === 'number' ? distance.toFixed(4) : distance}</span>
                        </div>
                        <div class="result-source">
                            <strong>📄 Original File:</strong> ${originalFilename}
                        </div>
                        <div class="result-content">
                            ${content}
                        </div>
                        <div class="result-meta">
                            <span class="result-chunk">Chunk ID: ${chunkId}</span>
                        </div>
                    </div>
                `;
            });
            
            html += '</div>';
        }
        
        this.searchResults.innerHTML = html;
    }

    viewCollectionDetails(collectionName) {
        this.collectionSelector.value = collectionName;
        this.loadCollectionDetailsData();
    }

    testCollectionSearch(collectionName) {
        this.searchQuery.value = `test query for ${collectionName}`;
        this.testSemanticSearch();
    }

    populateCollectionSelector(collections) {
        this.collectionSelector.innerHTML = '<option value="">Select a collection to explore...</option>';
        
        collections.forEach(collection => {
            const option = document.createElement('option');
            option.value = collection.name;
            
            // Try to extract original filename from collection name
            // Collection names are typically: Document{id}_{filename}
            let displayName = collection.name;
            if (collection.name.startsWith('Document')) {
                // Extract the document ID part
                const parts = collection.name.split('_');
                if (parts.length >= 2) {
                    const docId = parts[0].replace('Document', '');
                    displayName = `Document (${docId})`;
                }
            }
            
            option.textContent = displayName;
            this.collectionSelector.appendChild(option);
        });
    }
    
    // Chunk size configuration methods
    setChunkSize(size) {
        this.chunkSizeSlider.value = size;
        this.chunkSizeValue.textContent = size;
        this.updateChunkOverlap(size);
        this.updatePresetButtons(size);
    }
    
    updateChunkOverlap(chunkSize) {
        const overlap = Math.max(50, Math.floor(chunkSize / 5)); // 20% overlap, minimum 50
        this.chunkOverlapSlider.value = overlap;
        this.chunkOverlapValue.textContent = overlap;
    }
    
    updatePresetButtons(selectedSize) {
        this.presetButtons.forEach(btn => {
            btn.classList.remove('active');
            if (parseInt(btn.dataset.size) === selectedSize) {
                btn.classList.add('active');
            }
        });
    }
    
    getChunkConfig() {
        return {
            chunkSize: parseInt(this.chunkSizeSlider.value),
            chunkOverlap: parseInt(this.chunkOverlapSlider.value)
        };
    }
    
    async loadOriginalFilenames(collections) {
        for (const collection of collections) {
            try {
                const response = await fetch(`/api/database/collections/${collection.name}/details`);
                if (response.ok) {
                    const data = await response.json();
                    if (data.documents && data.documents.length > 0) {
                        const originalFilename = data.documents[0].original_filename || 'Unknown';
                        const filenameElement = this.collectionsExplorer.querySelector(`[data-collection="${collection.name}"] .original-filename`);
                        if (filenameElement) {
                            filenameElement.textContent = originalFilename;
                        }
                    }
                }
            } catch (error) {
                console.error(`Error loading filename for collection ${collection.name}:`, error);
                const filenameElement = this.collectionsExplorer.querySelector(`[data-collection="${collection.name}"] .original-filename`);
                if (filenameElement) {
                    filenameElement.textContent = 'Error loading filename';
                }
            }
        }
    }
}

// Initialize the app when the page loads
document.addEventListener('DOMContentLoaded', () => {
    window.app = new AgenticRAGApp();
}); 